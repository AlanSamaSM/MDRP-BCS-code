"""
compare_runs.py – Compara los CSV por semilla de dos corridas
=============================================================

Para cada CSV de <nueva>/S*_seed*/ busca el mismo archivo en <referencia> y lo
clasifica como:

  idéntico            mismos bytes.
  igual (redondeo)    mismas filas, columnas y textos, y números iguales con
                      tolerancia relativa --rtol. Son diferencias de punto
                      flotante entre plataformas: p. ej., la distancia Haversine
                      de los controles euclidianos calculada en macOS o en Linux.
  diferente           cualquier otra diferencia, o archivo faltante.

Termina con código 1 si algún archivo es diferente.

Uso:
  python scripts/compare_runs.py results/experiments/<nueva> results/experiments/<referencia>
"""
import argparse
import filecmp
import glob
import os
import sys

import numpy as np
import pandas as pd


def within_tolerance(new_path, ref_path, rtol, atol):
    a, b = pd.read_csv(new_path), pd.read_csv(ref_path)
    if list(a.columns) != list(b.columns) or a.shape != b.shape:
        return False, "columnas o filas distintas", 0.0
    worst = 0.0
    for col in a.columns:
        x, y = a[col], b[col]
        if x.dtype.kind in "if" and y.dtype.kind in "if":
            xv, yv = x.to_numpy(float), y.to_numpy(float)
            if not np.array_equal(np.isnan(xv), np.isnan(yv)):
                return False, f"valores faltantes distintos en {col}", 0.0
            mask = ~np.isnan(xv)
            if not np.allclose(xv[mask], yv[mask], rtol=rtol, atol=atol):
                return False, f"columna {col}", 0.0
            if mask.any():
                rel = np.abs(xv[mask] - yv[mask]) / np.maximum(np.abs(yv[mask]), 1e-300)
                worst = max(worst, float(rel.max()))
        elif not x.equals(y):
            return False, f"columna {col}", 0.0
    return True, "", worst


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("new_run")
    parser.add_argument("ref_run")
    parser.add_argument("--rtol", type=float, default=1e-9, help="Tolerancia relativa (default: %(default)s)")
    parser.add_argument("--atol", type=float, default=1e-9, help="Tolerancia absoluta (default: %(default)s)")
    args = parser.parse_args()

    for d in (args.new_run, args.ref_run):
        if not os.path.isdir(d):
            sys.exit(f"No existe {d}")

    files = sorted(glob.glob(os.path.join(args.new_run, "S*_seed*", "*.csv")))
    if not files:
        sys.exit(f"No hay CSV por semilla en {args.new_run}")

    identical, close, different, worst = 0, 0, [], 0.0
    for f in files:
        rel_path = os.path.relpath(f, args.new_run)
        ref = os.path.join(args.ref_run, rel_path)
        if not os.path.exists(ref):
            different.append((rel_path, "no existe en la referencia"))
        elif filecmp.cmp(f, ref, shallow=False):
            identical += 1
        else:
            ok, why, w = within_tolerance(f, ref, args.rtol, args.atol)
            if ok:
                close += 1
                worst = max(worst, w)
            else:
                different.append((rel_path, why))

    for rel_path, why in different[:20]:
        print(f"  DIFERENTE: {rel_path} ({why})")
    if len(different) > 20:
        print(f"  ... y {len(different) - 20} más")
    msg = f"Comparación {os.path.basename(os.path.normpath(args.new_run))} vs {os.path.basename(os.path.normpath(args.ref_run))}: {identical} idénticos"
    if close:
        msg += f", {close} iguales salvo redondeo (máx. diferencia relativa {worst:.1e})"
    msg += f", {len(different)} diferentes"
    print(msg)
    sys.exit(1 if different else 0)


if __name__ == "__main__":
    main()
