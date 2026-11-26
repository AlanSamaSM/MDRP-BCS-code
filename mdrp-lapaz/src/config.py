from datetime import timedelta
OPTIMIZATION_FREQUENCY = timedelta(minutes=5)
ASSIGNMENT_HORIZON = timedelta(minutes=20)
TARGET_CLICK_TO_DOOR = timedelta(minutes=40)
MAX_CLICK_TO_DOOR = timedelta(minutes=90)
SERVICE_TIME = timedelta(minutes=4)


MAX_TARGET_BUNDLE_SIZE = 5
MAX_BUNDLE_SIZE = 4
TARGET_ORDERS_PER_COURIER = 18

GROUP_I_PENALTY = 100
GROUP_II_PENALTY = 50

FRESHNESS_PENALTY_BETA = 0.1
PICKUP_DELAY_THETA = 0.1

DELTA_1 = timedelta(minutes=20)
DELTA_2 = timedelta(minutes=20)

MAX_WAIT_BEFORE_FORCED_COMMIT = timedelta(minutes=10)

MIN_PAY_PER_HOUR = 15.0
PAY_PER_ORDER = 10.0

