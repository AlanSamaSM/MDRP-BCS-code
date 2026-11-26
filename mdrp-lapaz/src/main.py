import folium
import polyline
import os
import pandas as pd
from datetime import datetime
from src.bundling import compute_target_bundle_size, generate_bundles_for_restaurant
from src.asignaciontentativa import assign_bundles_to_couriers, assign_order_to_nearest_courier
from src.config import PAY_PER_ORDER, MIN_PAY_PER_HOUR, ASSIGNMENT_HORIZON, OPTIMIZATION_FREQUENCY, SERVICE_TIME
from collections import deque

class Order:
    def __init__(self, order_id, restaurant, placement_time, ready_time, dropoff_loc):
        self.restaurant = restaurant
        self.placement_time = placement_time
        self.ready_time = ready_time
        self.dropoff_loc = dropoff_loc
        self.status = "pending"
        self.pickup_time = None
        self.delivery_time = None
        self.id = order_id
        self.courier_id = None
        self.bundle_size = 1
        self.routing_source = None

    def get_click_to_door(self):
        if self.delivery_time:
            return (self.delivery_time - self.placement_time).total_seconds() / 60.0
        return None

    def get_ready_to_pickup(self):
        if self.pickup_time:
            return (self.pickup_time - self.ready_time).total_seconds() / 60.0
        return None

class Courier:
    def __init__(self, courier_id, on_time, off_time, location):
        self.id = courier_id
        self.on_time = on_time
        self.off_time = off_time
        self.location = location
        self.current_route = None
        self.route_history = []
        self.earnings = 0.0
        self.orders_delivered = 0
        self.total_distance = 0.0
        self.shift_started = False
        self.bundles_picked_up = 0
        self.driving_time = 0.0
        self.service_time = 0.0

    def shift_duration_hours(self):
        diff = (self.off_time - self.on_time).total_seconds() / 3600.0
        return diff if diff > 0 else 0

    def final_compensation(self):

        pay_by_orders = self.orders_delivered * PAY_PER_ORDER
        pay_by_minimum = self.shift_duration_hours() * MIN_PAY_PER_HOUR
        if pay_by_orders < pay_by_minimum:
            self.earnings = pay_by_minimum
        else:
            self.earnings = pay_by_orders


def run_simulation(orders, couriers, restaurants, simulation_end, start_time=None, results_path="results/simulation_results.csv", courier_results_path=None):
    print(f"=== ENTERING run_simulation ===")
    print(f"  Orders: {len(orders)}, Couriers: {len(couriers)}, Restaurants: {len(restaurants)}")

    if start_time is None:
        start_time = datetime(2025, 1, 1, 8, 0)
    current_time = start_time

    print(f"  Start time: {start_time}, End time: {simulation_end}")

    order_queue = deque(sorted(orders, key=lambda o: o.placement_time))
    active_couriers = []

    use_fcfs = os.environ.get('FCFS_POLICY') == '1'
    policy_label = 'fcfs' if use_fcfs else 'rh'
    print(f"  Policy: {'FCFS' if use_fcfs else 'Rolling Horizon'}")

    delivered_orders = []

    visualized_deliveries_count = 0

    print(f"=== STARTING SIMULATION LOOP ===")

    update_first = os.environ.get('UPDATE_BEFORE_ASSIGN') == '1'

    def update_routes():
        nonlocal visualized_deliveries_count
        for c in active_couriers:
            if c.current_route and current_time >= c.current_route['completion_time']:
                if c.current_route['commitment_type'] == 'final':
                    route_data = c.current_route['route']
                    _routing_src = route_data.get('routing_source', 'osrm')
                    orders_in_route = c.current_route['orders']
                    for o, dropoff_time in zip(orders_in_route, c.current_route['dropoff_times']):
                        if o.status == 'delivered':
                            raise RuntimeError(f"Order {o.id} delivered twice (courier {c.id})")
                        o.status = 'delivered'
                        o.pickup_time = c.current_route['pickup_time']
                        o.delivery_time = dropoff_time
                        o.courier_id = c.id
                        o.bundle_size = len(orders_in_route)
                        o.routing_source = _routing_src
                        c.orders_delivered += 1
                        delivered_orders.append(o)
                        print(f"Order {o.id} delivered via {_routing_src}.")
                    c.bundles_picked_up += 1
                    c.service_time += (SERVICE_TIME * (1 + len(orders_in_route))).total_seconds() / 60.0
                route_data = c.current_route['route']
                c.location = c.current_route['waypoints'][-1]
                c.total_distance += route_data['distance'] / 1000
                c.driving_time += route_data['duration'] / 60.0
                c.route_history.append(c.current_route)
                if visualized_deliveries_count < 10 and c.current_route['commitment_type'] == 'final':
                    visualized_deliveries_count += 1
                    save_route_map(
                        c.current_route,
                        policy_label,
                        visualized_deliveries_count,
                    )
                c.current_route = None

    iteration_count = 0

    while current_time < simulation_end:
        iteration_count += 1
        if iteration_count % 10 == 0:
            print(f"\n--- Simulation time: {current_time} (iteration {iteration_count}) ---")

        for c in couriers:
            if c.on_time <= current_time and c not in active_couriers:
                active_couriers.append(c)
                c.shift_started = True

        while order_queue and order_queue[0].placement_time <= current_time:
            new_order = order_queue.popleft()
            new_order.status = 'ready'
            new_order.restaurant.orders.append(new_order)

        if update_first:
            update_routes()

        print(f"[{current_time}] Running assignment logic...")
        available_couriers = [c for c in active_couriers if not c.current_route and c.off_time > current_time]

        if use_fcfs:
            pending_orders = sorted(
                (o for rest in restaurants for o in rest.orders if o.status == 'ready'),
                key=lambda o: o.placement_time,
            )
            for order in pending_orders:
                assign_order_to_nearest_courier(order, available_couriers, current_time)
        else:
            orders_ready = [o for rest in restaurants for o in rest.orders if o.status == "ready" and o.ready_time <= current_time + ASSIGNMENT_HORIZON]
            couriers_available_hor = [c for c in available_couriers if c.off_time >= current_time + ASSIGNMENT_HORIZON]
            couriers_on_duty_hor = [c for c in active_couriers if c.off_time >= current_time + ASSIGNMENT_HORIZON]

            print(f"  RH: {len(orders_ready)} orders ready, {len(couriers_available_hor)} couriers in horizon")

            target_bundle_size = compute_target_bundle_size(
                current_time,
                orders_ready,
                couriers_on_duty_hor,
            )
            print(f"  RH: target_bundle_size = {target_bundle_size}")

            all_bundles = []
            for rest in restaurants:
                rst_bundles = generate_bundles_for_restaurant(
                    rest,
                    current_time,
                    target_bundle_size,
                    len(couriers_available_hor),
                )
                if rst_bundles:
                    all_bundles.extend(rst_bundles)

            print(f"  RH: Generated {len(all_bundles)} bundles from {len(restaurants)} restaurants")

            assign_bundles_to_couriers(available_couriers, all_bundles, current_time)
            print(f"  RH: Bundle assignment complete")
        print(f"[{current_time}] Assignment logic finished.")

        if not update_first:
            update_routes()

        current_time += OPTIMIZATION_FREQUENCY

    for c in couriers:
        c.final_compensation()

    courier_summary_df = pd.DataFrame.from_records([
        {
            'courier_id': c.id,
            'orders_delivered': c.orders_delivered,
            'total_distance_km': c.total_distance,
            'shift_duration_hours': c.shift_duration_hours(),
            'bundles_picked_up': c.bundles_picked_up,
            'driving_time_minutes': c.driving_time,
            'service_time_minutes': c.service_time,
        } for c in couriers
    ])
    if courier_results_path:
        courier_summary_df.to_csv(courier_results_path, index=False)

    for c in couriers:
        print(f"Courier {c.id}: orders={c.orders_delivered}, earnings=${c.earnings:.2f}, distance={c.total_distance:.2f}km")

    all_orders_df = pd.DataFrame.from_records([
        {
            'order_id': o.id,
            'status': o.status,
            'placement_time': o.placement_time,
            'ready_time': o.ready_time,
            'pickup_time': o.pickup_time,
            'delivery_time': o.delivery_time,
            'click_to_door': o.get_click_to_door(),
            'ready_to_pickup': o.get_ready_to_pickup(),
            'courier_id': o.courier_id,
            'bundle_size': o.bundle_size,
            'routing_source': o.routing_source
        } for o in orders
    ])
    all_orders_df.to_csv(results_path, index=False)


def visualize_route(courier_route):
    """Genera un mapa con la ruta del courier seleccionado."""
    route = courier_route['route']
    coords = polyline.decode(route['geometry'])

    m = folium.Map(location=coords[0], zoom_start=13)
    folium.PolyLine(coords, color='blue', weight=2.5, opacity=1).add_to(m)

    for order in courier_route['orders']:
        folium.Marker(
            location=order.restaurant.location,
            popup="Restaurant",
            icon=folium.Icon(color='red')
        ).add_to(m)

        folium.Marker(
            location=order.dropoff_loc,
            popup=f"Customer: {order.placement_time.strftime('%H:%M')}",
            icon=folium.Icon(color='green')
        ).add_to(m)

    return m

def save_route_map(courier_route, policy_label, delivery_number):
    """Save a route visualization to results/maps/<policy>/delivery_<n>.html."""
    m = visualize_route(courier_route)
    base_dir = os.path.join(os.path.dirname(__file__), '..', 'results', 'maps', policy_label)
    os.makedirs(base_dir, exist_ok=True)
    filename = f"delivery_{delivery_number:02d}.html"
    filepath = os.path.join(base_dir, filename)
    m.save(filepath)
    rel_path = os.path.join('results', 'maps', policy_label, filename)
    print(f"    Saved route map: {rel_path}")
    return filepath


class Restaurant:
    def __init__(self, rest_id, location):
        self.id = rest_id
        self.location = location
        self.orders = []
