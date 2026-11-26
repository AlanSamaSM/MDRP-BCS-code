"""
paper_tables.py – Cifras del artículo a partir de las corridas
==============================================================

Lee las corridas de referencia (o las indicadas por argumento) y escribe en
results/paper/ un CSV por tabla y figura del artículo, más text_numbers.csv con
las cifras que se citan en el texto.

  table1_scenarios.csv     Tabla 1: órdenes, flota y razón por escenario
  table2_quality.csv       Tabla 2 y Fig. 3: CtD medio y P90, SLA y órdenes sin entregar
  fig2_boxplot.csv         Fig. 2: cuartiles y bigotes (1.5 IQR) del CtD de las órdenes entregadas
  table3_wilcoxon.csv      Tabla 3: Wilcoxon pareada por semilla y prueba de Friedman
  table4_phase_order.csv   Tabla 4: configuración base frente a orden inverso de las fases
  table5_efficiency.csv    Tabla 5: RtP, distancia por pedido, utilización, agrupamiento y costo
  text_numbers.csv         Instancias, agrupamiento, huecos entre viajes, red vial, controles y cómputo

Todos los promedios son sobre las 10 semillas, y los cambios relativos se calculan
sobre los promedios.

Uso:
  python scripts/paper_tables.py
  python scripts/paper_tables.py --main results/experiments/<run> --out results/paper_nuevo
"""
import argparse
import glob
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

BASE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(BASE_PATH, "scripts"))

from run_experiments import SCENARIOS, calculate_kpis

EXP = os.path.join("results", "experiments")
SCEN = [s["name"] for s in SCENARIOS]
RHO = {s["name"]: s["orders_per_courier"] for s in SCENARIOS}
POLYGON_COORDS = [
    (24.124041, -110.311612),
    (24.133011, -110.335855),
    (24.159317, -110.309647),
    (24.147104, -110.292893),
]


def short(scenario):
    return scenario.split("_")[0]


def run_files(run_dir):
    out = {}
    for d in sorted(glob.glob(os.path.join(run_dir, "S*_seed*"))):
        scenario, seed = os.path.basename(d).split("_seed")
        files = {}
        for kind in ["fcfs_results", "fcfs_couriers", "rh_results", "rh_couriers"]:
            match = glob.glob(os.path.join(d, f"*_{kind}.csv"))
            if not match:
                sys.exit(f"Falta *_{kind}.csv en {d}")
            files[kind] = match[0]
        out[(scenario, int(seed))] = files
    if not out:
        sys.exit(f"No hay corridas por semilla en {run_dir}")
    return out


def per_seed(run_dir):
    rows = []
    for (scenario, seed), f in run_files(run_dir).items():
        fr, rr = pd.read_csv(f["fcfs_results"]), pd.read_csv(f["rh_results"])
        fc, rc = pd.read_csv(f["fcfs_couriers"]), pd.read_csv(f["rh_couriers"])
        n = len(fr)
        row = {"scenario": scenario, "seed": seed, "orders": n, "couriers": len(fc)}
        for pol, df, c in [("FCFS", fr, fc), ("RH", rr, rc)]:
            row[f"{pol} CtD"] = df.loc[df["status"] == "delivered", "click_to_door"].mean()
            for k, v in calculate_kpis(df, c, n).items():
                row[f"{pol} {k}"] = v
        rows.append(row)
    return pd.DataFrame(rows).sort_values(["scenario", "seed"]).reset_index(drop=True)


def delivered(run_dir, scenario, policy):
    frames = []
    for (sc, seed), f in run_files(run_dir).items():
        if sc == scenario:
            d = pd.read_csv(f[f"{policy}_results"])
            d = d[d["status"] == "delivered"].copy()
            d["seed"] = seed
            frames.append(d)
    return pd.concat(frames, ignore_index=True)


def means(ps):
    return ps.groupby("scenario").mean(numeric_only=True).reindex(SCEN)


def rel(a, b):
    return (b - a) / abs(a) * 100


def wilcoxon_p(x, y):
    d = np.asarray(x, float) - np.asarray(y, float)
    if np.allclose(d, 0):
        return float("nan")
    return float(wilcoxon(x, y).pvalue)


def table1(ps):
    rows = []
    for sc in SCEN:
        g = ps[ps["scenario"] == sc]
        rows.append({
            "Escenario": short(sc),
            "rho": RHO[sc],
            "Repartidores min": int(g["couriers"].min()),
            "Repartidores max": int(g["couriers"].max()),
            "Órdenes min": int(g["orders"].min()),
            "Órdenes max": int(g["orders"].max()),
        })
    return pd.DataFrame(rows)


def table2(m):
    rows = []
    for sc in SCEN:
        r = m.loc[sc]
        rows.append({
            "Escenario": short(sc),
            "CtD FCFS": r["FCFS CtD"],
            "CtD RH": r["RH CtD"],
            "CtD Δ (%)": rel(r["FCFS CtD"], r["RH CtD"]),
            "P90 FCFS": r["FCFS P90 CTD (min)"],
            "P90 RH": r["RH P90 CTD (min)"],
            "P90 Δ (%)": rel(r["FCFS P90 CTD (min)"], r["RH P90 CTD (min)"]),
            "SLA FCFS": r["FCFS SLA Compliance (%)"],
            "SLA RH": r["RH SLA Compliance (%)"],
            "SLA Δ (pp)": r["RH SLA Compliance (%)"] - r["FCFS SLA Compliance (%)"],
            "SLA todas FCFS": r["FCFS SLA All Orders (%)"],
            "SLA todas RH": r["RH SLA All Orders (%)"],
            "Sin entregar FCFS": r["FCFS % Undelivered"],
            "Sin entregar RH": r["RH % Undelivered"],
        })
    return pd.DataFrame(rows)


def fig2(run_dir):
    rows = []
    for sc in SCEN:
        for pol in ["fcfs", "rh"]:
            x = delivered(run_dir, sc, pol)["click_to_door"].to_numpy()
            q1, med, q3 = np.percentile(x, [25, 50, 75])
            iqr = q3 - q1
            rows.append({
                "Escenario": short(sc),
                "Política": pol.upper(),
                "Bigote inferior": x[x >= q1 - 1.5 * iqr].min(),
                "Q1": q1,
                "Mediana": med,
                "Q3": q3,
                "Bigote superior": x[x <= q3 + 1.5 * iqr].max(),
                "n órdenes": len(x),
            })
    return pd.DataFrame(rows)


def table3(run_dir):
    path = os.path.join(run_dir, "seed_level_tests.csv")
    if not os.path.exists(path):
        sys.exit(f"Falta {path}; ejecute antes scripts/statistical_analysis.py --run-dir {run_dir}")
    t = pd.read_csv(path)
    fr = pd.read_csv(os.path.join(run_dir, "friedman_omnibus.csv"))
    rows = []
    for sc in SCEN:
        for metric, label, k in [("Click-to-Door (min)", "CtD (min)", 1), ("SLA Compliance (≤40 min)", "SLA (%)", 100)]:
            r = t[(t["Base_Scenario"] == sc) & (t["Metric"] == metric)].iloc[0]
            rows.append({
                "Escenario": short(sc),
                "Métrica": label,
                "Media FCFS": r["Mean_FCFS"] * k,
                "Media RH": r["Mean_RH"] * k,
                "Δ FCFS−RH": r["Mean_Diff_FCFS_minus_RH"] * k,
                "IC 95% inf": r["CI_low_95"] * k,
                "IC 95% sup": r["CI_high_95"] * k,
                "p": r["p_value_seed"],
                "r_rb": r["Rank_Biserial_r_seed"],
            })
    out = pd.DataFrame(rows)
    out["Friedman chi2"] = float(fr["Friedman_statistic"].iloc[0])
    out["Friedman p"] = float(fr["p_value"].iloc[0])
    return out


def wins(ps, sc):
    g = ps[ps["scenario"] == sc]
    rh = int((g["RH CtD"] < g["FCFS CtD"]).sum())
    n = len(g)
    return f"RH ({rh}/{n})" if rh > n - rh else f"FCFS ({n - rh}/{n})"


def table4(base, inv):
    mb, mi = means(base), means(inv)
    rows = []
    for sc in SCEN:
        gi = inv[inv["scenario"] == sc]
        rows.append({
            "Escenario": short(sc),
            "Δ CtD (%) base": rel(mb.loc[sc, "FCFS CtD"], mb.loc[sc, "RH CtD"]),
            "Δ CtD (%) inversa": rel(mi.loc[sc, "FCFS CtD"], mi.loc[sc, "RH CtD"]),
            "Δ SLA (pp) base": mb.loc[sc, "RH SLA Compliance (%)"] - mb.loc[sc, "FCFS SLA Compliance (%)"],
            "Δ SLA (pp) inversa": mi.loc[sc, "RH SLA Compliance (%)"] - mi.loc[sc, "FCFS SLA Compliance (%)"],
            "Gana CtD base": wins(base, sc),
            "Gana CtD inversa": wins(inv, sc),
            "CtD FCFS inversa": mi.loc[sc, "FCFS CtD"],
            "CtD RH inversa": mi.loc[sc, "RH CtD"],
            "p Wilcoxon CtD inversa": wilcoxon_p(gi["FCFS CtD"], gi["RH CtD"]),
            "p Wilcoxon SLA inversa": wilcoxon_p(gi["FCFS SLA Compliance (%)"], gi["RH SLA Compliance (%)"]),
        })
    return pd.DataFrame(rows)


def table5(m):
    rows = []
    for sc in SCEN:
        r = m.loc[sc]
        rows.append({
            "Escenario": short(sc),
            "RtP FCFS": r["FCFS Avg RTP (min)"],
            "RtP RH": r["RH Avg RTP (min)"],
            "Dist/pedido FCFS": r["FCFS Dist/Order (km)"],
            "Dist/pedido RH": r["RH Dist/Order (km)"],
            "Dist/pedido Δ (%)": rel(r["FCFS Dist/Order (km)"], r["RH Dist/Order (km)"]),
            "Utilización FCFS": r["FCFS Utilization (%)"],
            "Utilización RH": r["RH Utilization (%)"],
            "Agrupamiento RH": r["RH Avg Bundle Size"],
            "Costo/pedido FCFS": r["FCFS Cost/Order ($)"],
            "Costo/pedido RH": r["RH Cost/Order ($)"],
        })
    return pd.DataFrame(rows)


def p1_gap(run_dir, scenario, policy):
    values = []
    for (sc, seed), f in run_files(run_dir).items():
        if sc != scenario:
            continue
        d = pd.read_csv(f[f"{policy}_results"], parse_dates=["pickup_time", "delivery_time"])
        d = d[d["status"] == "delivered"]
        gaps = []
        for _, dd in d.groupby("courier_id"):
            t = dd.groupby("pickup_time")["delivery_time"].max().sort_index()
            ends = t.values[:-1] + np.timedelta64(120, "s")
            gaps += list((t.index.values[1:] - ends) / np.timedelta64(1, "m"))
        values.append(np.percentile(gaps, 1))
    return float(np.mean(values))


def polygon_area_km2():
    kx, ky = 111.32 * math.cos(math.radians(24.14)), 110.57
    xy = [(lon * kx, lat * ky) for lat, lon in POLYGON_COORDS]
    n = len(xy)
    return 0.5 * abs(sum(xy[i][0] * xy[(i + 1) % n][1] - xy[(i + 1) % n][0] * xy[i][1] for i in range(n)))


def advantage(ps):
    g = ps.set_index(["scenario", "seed"])
    return g["FCFS CtD"] - g["RH CtD"]


def text_numbers(a, base, inv, euc, kap, circuity_dir, timing_dirs, data_dir):
    rows = []

    def add(section, item, value):
        rows.append({"Sección": section, "Cifra": item, "Valor": value})

    orders = [len(pd.read_csv(p)) for p in sorted(glob.glob(os.path.join(data_dir, "synthetic_lapaz_orders_seed*.csv")))]
    add("Instancias", "Órdenes por semilla (mín)", min(orders))
    add("Instancias", "Órdenes por semilla (máx)", max(orders))
    prep = []
    for p in sorted(glob.glob(os.path.join(data_dir, "synthetic_lapaz_orders_seed*.csv"))):
        d = pd.read_csv(p, parse_dates=["created_at", "ready_at"])
        prep += list((d["ready_at"] - d["created_at"]).dt.total_seconds() / 60)
    add("Instancias", "Preparación P95 (min)", float(np.percentile(prep, 95)))
    add("Instancias", "Área del polígono (km²)", polygon_area_km2())

    pairs = pd.read_csv(os.path.join(circuity_dir, "circuity_pairs.csv"))
    summary = json.load(open(os.path.join(circuity_dir, "circuity_summary.json")))
    add("Instancias", "Distancia en línea recta, media (km)", pairs["haversine_m"].mean() / 1000)
    add("Instancias", "Distancia en línea recta, máxima (km)", pairs["haversine_m"].max() / 1000)

    mb, mi = means(base), means(inv)
    add("Calidad", "S1: FCFS entrega antes que RH, base (min)", mb.loc["S1_baja", "RH CtD"] - mb.loc["S1_baja", "FCFS CtD"])
    add("Calidad", "S1: FCFS entrega antes que RH, inversa (min)", mi.loc["S1_baja", "RH CtD"] - mi.loc["S1_baja", "FCFS CtD"])

    s1 = delivered(a, "S1_baja", "rh")
    s4 = delivered(a, "S4_alta", "rh")
    add("Agrupamiento", "S1: pedidos de RH que viajan solos (%)", (s1["bundle_size"] == 1).mean() * 100)
    add("Agrupamiento", "S4: pedidos de RH en agrupamientos de 3 o 4 (%)", s4["bundle_size"].isin([3, 4]).mean() * 100)

    for label, run in [("base", a), ("inversa", inv.attrs["run_dir"])]:
        vals = [p1_gap(run, sc, pol) for sc in SCEN for pol in ["fcfs", "rh"]]
        add("Orden de las fases", f"Hueco mínimo entre viajes (P1), {label}, mín (min)", min(vals))
        add("Orden de las fases", f"Hueco mínimo entre viajes (P1), {label}, máx (min)", max(vals))

    add("Red vial", "Pares restaurante-cliente", summary["pairs"])
    add("Red vial", "Distancia OSRM media (km)", summary["osrm_km_mean"])
    add("Red vial", "Distancia en línea recta media (km)", summary["haversine_km_mean"])
    add("Red vial", "Circuidad agregada κ", summary["circuity_aggregate"])
    add("Red vial", "Velocidad media OSRM (m/min)", summary["osrm_speed_m_per_min"])
    add("Red vial", "Velocidad del segundo control, 651.1/κ (m/min)", summary["osrm_speed_m_per_min"] / summary["circuity_aggregate"])

    me = means(euc)
    add("Controles", "S2: CtD FCFS, línea recta a 651 m/min (min)", me.loc["S2_moderada", "FCFS CtD"])
    add("Controles", "S2: CtD RH, línea recta a 651 m/min (min)", me.loc["S2_moderada", "RH CtD"])
    adv_o, adv_e, adv_k = advantage(base), advantage(euc), advantage(kap)
    shares, p_oe, p_ok = [], [], []
    for sc in SCEN:
        o, e, k = adv_o.loc[sc], adv_e.loc[sc], adv_k.loc[sc]
        add("Controles", f"{short(sc)}: ventaja de RH en CtD, OSRM (min)", o.mean())
        add("Controles", f"{short(sc)}: ventaja de RH en CtD, 651 m/min (min)", e.mean())
        add("Controles", f"{short(sc)}: ventaja de RH en CtD, 472 m/min (min)", k.mean())
        share = (k.mean() - e.mean()) / (o.mean() - e.mean()) * 100
        shares.append(share)
        add("Controles", f"{short(sc)}: reducción que desaparece con 472 m/min (%)", share)
        p_oe.append(wilcoxon_p(o.values, e.reindex(o.index).values))
        p_ok.append(wilcoxon_p(o.values, k.reindex(o.index).values))
    add("Controles", "Reducción que desaparece, mín (%)", min(shares))
    add("Controles", "Reducción que desaparece, máx (%)", max(shares))
    add("Controles", "p Wilcoxon ventaja OSRM vs 651 m/min, máx sobre escenarios", max(p_oe))
    add("Controles", "p Wilcoxon ventaja OSRM vs 472 m/min, máx sobre escenarios", max(p_ok))

    t_f, t_r, n_o = [], [], []
    for d in timing_dirs:
        c = pd.read_csv(os.path.join(d, "experiment_comparison.csv")).iloc[0]
        t_f.append(c["FCFS Time (s)"])
        t_r.append(c["RH Time (s)"])
        n_o.append(int(c["Orders"]))
    if t_f:
        add("Cómputo", "Órdenes de la instancia medida", n_o[0])
        add("Cómputo", "Tiempo FCFS por día simulado, mín (s)", min(t_f))
        add("Cómputo", "Tiempo FCFS por día simulado, máx (s)", max(t_f))
        add("Cómputo", "Tiempo RH por día simulado, mín (s)", min(t_r))
        add("Cómputo", "Tiempo RH por día simulado, máx (s)", max(t_r))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--main", default=os.path.join(EXP, "20261023_233115_osrm"), help="Campaña OSRM principal")
    parser.add_argument("--updfirst", default=os.path.join(EXP, "20261024_updfirst_osrm"), help="Orden inverso de las fases")
    parser.add_argument("--euclid", default=os.path.join(EXP, "20261023_232220_euclid"), help="Control a 651.1 m/min")
    parser.add_argument("--kappa", default=os.path.join(EXP, "20261024_euclid_kappa"), help="Control a 472.1 m/min")
    parser.add_argument("--timing", default=os.path.join(EXP, "20261024_timing_S*"), help="Patrón de las corridas de tiempo")
    parser.add_argument("--circuity", default=os.path.join("results", "circuity"), help="Carpeta de circuity.py")
    parser.add_argument("--data", default="data", help="Carpeta de las instancias")
    parser.add_argument("--out", default=os.path.join("results", "paper"), help="Carpeta de salida")
    args = parser.parse_args()

    path = lambda p: p if os.path.isabs(p) else os.path.join(BASE_PATH, p)
    main_dir, upd_dir = path(args.main), path(args.updfirst)
    euc_dir, kap_dir = path(args.euclid), path(args.kappa)
    out = path(args.out)
    os.makedirs(out, exist_ok=True)

    print("Leyendo corridas...")
    base, inv, euc, kap = per_seed(main_dir), per_seed(upd_dir), per_seed(euc_dir), per_seed(kap_dir)
    inv.attrs["run_dir"] = upd_dir
    m = means(base)

    tables = {
        "table1_scenarios.csv": table1(base),
        "table2_quality.csv": table2(m),
        "fig2_boxplot.csv": fig2(main_dir),
        "table3_wilcoxon.csv": table3(main_dir),
        "table4_phase_order.csv": table4(base, inv),
        "table5_efficiency.csv": table5(m),
        "text_numbers.csv": text_numbers(
            main_dir, base, inv, euc, kap, path(args.circuity),
            sorted(glob.glob(path(args.timing))), path(args.data),
        ),
    }

    pd.set_option("display.width", 200)
    pd.set_option("display.max_columns", 30)
    for name, df in tables.items():
        df.round(4).to_csv(os.path.join(out, name), index=False)
        print(f"\n== {name}")
        print(df.to_string(index=False, float_format=lambda v: f"{v:.4f}" if abs(v) < 1 else f"{v:.2f}"))
    print(f"\nArchivos en {out}")


if __name__ == "__main__":
    main()
