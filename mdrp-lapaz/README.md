# MDRP La Paz: despacho de entregas de comida sobre la red vial real

Simulador por eventos del *Meal Delivery Routing Problem* (MDRP) que compara dos políticas de despacho sobre la red vial de La Paz, Baja California Sur:

- **FCFS:** cada orden se asigna al repartidor libre más cercano.
- **Rolling Horizon (RH):** cada 5 min se agrupan órdenes del mismo restaurante y se asignan con compromiso en dos etapas (Reyes et al., 2018).

Las rutas y los tiempos de viaje se consultan a un servidor [OSRM](https://project-osrm.org/) 5.27.1 con datos de OpenStreetMap. El repositorio incluye todo lo necesario para regenerar los resultados del artículo:

- el código;
- los datos de la red, ya preprocesados;
- las instancias;
- los comandos exactos de cada campaña;
- las corridas de referencia.

> **English summary.** Event-driven simulator of the Meal Delivery Routing Problem comparing FCFS and Rolling-Horizon dispatching on the real road network of La Paz, Mexico, with routes from OSRM 5.27.1.
> Everything runs in Docker:
> ```bash
> docker compose up -d osrm
> docker compose run --rm sim bash reproduce.sh smoke
> ```
> The second command reproduces one reference run and checks it byte by byte. `reproduce.sh` reruns every campaign of the paper, and `scripts/paper_tables.py` regenerates every table and figure value. Code: MIT. Road-network data: ODbL (© OpenStreetMap contributors).

## Requisitos

- [Docker](https://docs.docker.com/get-docker/) con Compose v2, en Linux, macOS (Intel o Apple Silicon) o Windows. No hace falta instalar Python.
- Unos 2 GB libres de disco y 2 GB de RAM.
- Docker descarga la imagen oficial `ghcr.io/project-osrm/osrm-backend:v5.27.1`, fijada por *digest*. También construye la imagen del simulador (`python:3.11-slim` con las versiones de `requirements.txt`).

## Inicio rápido

```bash
git clone https://github.com/AlanSamaSM/mdrp-lapaz-bcs.git
cd mdrp-lapaz-bcs
docker compose up -d osrm
docker compose run --rm sim bash reproduce.sh smoke
```

`smoke` simula el escenario S1 con la semilla 2025, con ambas políticas, y compara los cuatro CSV resultantes con los de `results/experiments/20261024_repro_check/`. Tarda alrededor de 1 min. El resultado esperado es:

```
Comparación <fecha>_smoke vs 20261024_repro_check: 4 idénticos, 0 diferentes
```

`bash reproduce.sh help` lista todos los objetivos. Para detener el servidor, use `docker compose down`.

## Reproducir las campañas del artículo

Cada objetivo de `reproduce.sh` corre con `docker compose run --rm sim bash reproduce.sh <objetivo>`.

- Cada corrida escribe en una carpeta nueva `results/experiments/<fecha>_<objetivo>/`.
- Al terminar, `scripts/compare_runs.py` compara los CSV por semilla con la corrida de referencia. Clasifica cada archivo como idéntico (mismos bytes), igual salvo redondeo (números iguales con tolerancia relativa de 1e-9) o diferente.
- Las corridas de referencia no se modifican.
- Las bitácoras quedan en `results/logs/`.

| Objetivo | Qué ejecuta | Referencia | Tiempo aprox.* |
|---|---|---|---|
| `smoke` | S1, semilla 2025, OSRM | `20261024_repro_check` | 1 min |
| `smoke-euclid` | S1, semilla 2025, sin OSRM (línea recta a 651.1 m/min) | `20261023_232220_euclid` | < 1 min |
| `circuity` | Circuidad κ y velocidad media de la red, 10 184 pares restaurante–cliente | `results/circuity/` | < 1 min |
| `main` | Campaña principal: S1–S4 × semillas 2025–2034 × FCFS/RH (80 corridas), estadística, figuras y verificaciones | `20261023_233115_osrm` | 10 min |
| `euclid` | Primer control: línea recta a la velocidad media de OSRM (651.1 m/min) | `20261023_232220_euclid` | 1 min |
| `kappa` | Segundo control: línea recta a 651.1 / κ = 472.1 m/min | `20261024_euclid_kappa` | 1 min |
| `updfirst` | Orden inverso de las fases de cada época (registrar rutas y luego asignar) | `20261024_updfirst_osrm` | 10 min |
| `timing` | Tiempo de cómputo por escenario, semilla 2025, un proceso | `20261024_timing_S*` | 4 min |
| `all` | Todo lo anterior y `paper` | | 30 min |

\* Medido con Docker Desktop en un Apple M1 Pro; las campañas usan 5 procesos en paralelo. En otro equipo puede variar. Los segundos de cómputo que reporta el artículo se midieron sin Docker en ese mismo equipo, así que `timing` los reproduce solo en orden de magnitud. Su comparación de los CSV sí debe salir idéntica.

`reproduce.sh` corre estos comandos (ejemplo con la campaña principal):

```bash
export USE_EUCLIDEAN_ON_FAILURE=0
for p in 2025,2026 2027,2028 2029,2030 2031,2032 2033,2034; do
  python scripts/run_experiments.py --run-id <id> --no-analysis --seeds $p &
done; wait
python scripts/run_experiments.py --run-id <id> --analyze-only
python scripts/check_results.py results/experiments/<id>
python scripts/statistical_analysis.py --run-dir results/experiments/<id>
python scripts/plot_results.py --run-dir results/experiments/<id>
```

Los controles agregan `--euclidean --speed 651.1` o `--euclidean --speed 472.1`, y la prueba de robustez agrega `--update-first`. Esas banderas se repiten en `--analyze-only` para que `experiment_metadata.json` registre la configuración. `check_results.py` debe reportar 80/80: ninguna orden se recoge antes de estar lista ni se entrega antes de recogerse, no hay entregas duplicadas y ninguna ruta usó el respaldo en línea recta.

## De los resultados al artículo

```bash
docker compose run --rm sim bash reproduce.sh paper
```

`scripts/paper_tables.py` lee las corridas de referencia y escribe en `results/paper/` un CSV por tabla o figura. Con `--main`, `--updfirst`, `--euclid`, `--kappa` y `--timing` se le indican corridas nuevas.

| Artículo | Archivo en `results/paper/` | Fuente |
|---|---|---|
| Tabla 1 (escenarios y flota) | `table1_scenarios.csv` | Corridas por semilla de `20261023_233115_osrm` |
| Tabla 2 y Fig. 3 (calidad de servicio) | `table2_quality.csv` | Ídem; equivale a promediar `experiment_comparison.csv` por escenario |
| Fig. 2 (diagramas de caja del CtD) | `fig2_boxplot.csv` | CtD de las órdenes entregadas, 10 semillas juntas |
| Tabla 3 (Wilcoxon por semilla y Friedman) | `table3_wilcoxon.csv` | `seed_level_tests.csv` y `friedman_omnibus.csv` |
| Tabla 4 (orden de las fases) | `table4_phase_order.csv` | `20261023_233115_osrm` frente a `20261024_updfirst_osrm` |
| Tabla 5 (eficiencia y agrupamiento) | `table5_efficiency.csv` | Corridas por semilla de `20261023_233115_osrm` |
| Cifras del texto | `text_numbers.csv` | Instancias, agrupamiento, huecos entre viajes, red vial (`results/circuity/`), controles (`20261023_232220_euclid`, `20261024_euclid_kappa`) y cómputo (`20261024_timing_S*`) |

Los promedios son sobre las 10 semillas, y los cambios relativos (Δ %) se calculan sobre los promedios. La memoria por proceso que cita el artículo (< 225 MB) no se regenera con estos scripts.

## Configuración

**Parámetros del modelo** (`src/config.py`):

| Variable | Símbolo | Valor | Significado |
|---|---|---|---|
| `OPTIMIZATION_FREQUENCY` | f | 5 min | Duración de cada época de RH |
| `ASSIGNMENT_HORIZON` | Δu | 20 min | Horizonte de asignación |
| `DELTA_1`, `DELTA_2` | Δ1, Δ2 | 20 min | Anticipación de demanda y oferta para el tamaño objetivo Z_t |
| `TARGET_CLICK_TO_DOOR` / `MAX_CLICK_TO_DOOR` | τ / τ_max | 40 / 90 min | CtD objetivo (SLA) y máximo |
| `SERVICE_TIME` | s_r, s_o | 4 min | Servicio en restaurante y en cliente (la mitad al llegar y la mitad al salir) |
| `MAX_BUNDLE_SIZE` / `MAX_TARGET_BUNDLE_SIZE` | B_max | 4 / 5 | Tamaño máximo del agrupamiento y tope de Z_t |
| `FRESHNESS_PENALTY_BETA` | β | 0.1 | Peso del retraso en el costo de las rutas |
| `PICKUP_DELAY_THETA` | θ | 0.1 | Penalización por espera en el peso del emparejamiento |
| `MAX_WAIT_BEFORE_FORCED_COMMIT` | Δx | 10 min | Espera de una orden lista que fuerza el compromiso final |
| `GROUP_I_PENALTY`, `GROUP_II_PENALTY` | | 100, 50 | Prioridad de las órdenes atrasadas o que no se recogen a tiempo |
| `PAY_PER_ORDER` / `MIN_PAY_PER_HOUR` | p1 / p2 | $10 / $15 | Pago por orden y mínimo por hora |

**Escenarios** (`scripts/run_experiments.py`). La flota es max(10, ⌈N/ρ⌉), donde N es el número de órdenes de la instancia:

| Escenario | ρ (órdenes por repartidor) | Repartidores (semillas 2025–2034) |
|---|---|---|
| `S1_baja` | 18 | 55–59 |
| `S2_moderada` | 26 | 38–41 |
| `S3_media` | 35 | 29–30 |
| `S4_alta` | 52 | 19–21 |

**Banderas de `run_experiments.py`:**

- `--run-id`, `--seeds` y `--scenario`
- `--no-analysis` y `--analyze-only`; este último requiere `--run-id`
- `--euclidean --speed <m/min>`
- `--update-first`
- `--bundle-sizes`
- `--csv` y `--target-orders`

La lista completa sale con `python scripts/run_experiments.py --help`.

**Variables de entorno:**

| Variable | Default | Uso |
|---|---|---|
| `OSRM_URL` | `http://localhost:5000` | Servidor OSRM. En Docker Compose vale `http://osrm:5000` |
| `USE_EUCLIDEAN_ON_FAILURE` | `1` en el código; `0` en Compose y en `reproduce.sh` | Si es `1` y OSRM falla, usa línea recta a 320 m/min (`check_results.py` lo detecta) |
| `OSRM_TIMEOUT`, `OSRM_MAX_RETRIES`, `OSRM_BACKOFF_FACTOR` | 60 s, 5, 1.0 | Reintentos de las consultas HTTP |

`run_experiments.py` fija las variables `USE_EUCLIDEAN`, `METERS_PER_MINUTE`, `UPDATE_BEFORE_ASSIGN` y `FCFS_POLICY` a partir de sus banderas.

**Salidas de cada corrida.** `results/experiments/<id>/<escenario>_seed<N>/` contiene cuatro archivos:

- `*_fcfs_results.csv` y `*_rh_results.csv`, uno por orden: tiempos de colocación, preparación, recolección y entrega, CtD, RtP, repartidor, tamaño del agrupamiento y fuente de la ruta.
- `*_fcfs_couriers.csv` y `*_rh_couriers.csv`, uno por repartidor: órdenes, distancia, turno, agrupamientos y tiempos de manejo y servicio.

En la raíz de la corrida quedan `experiment_comparison.csv` (todos los KPIs por escenario y semilla), `experiment_summary.csv` y `experiment_metadata.json`. Con `statistical_analysis.py` se agregan las pruebas estadísticas, y con `plot_results.py`, las figuras.

## Datos

- **Instancias** (`data/synthetic_lapaz_orders_seed2025.csv` a `seed2034.csv`): entre 988 y 1 047 órdenes por día.
  - Se generaron con `scripts/make_synth_orders.py`: Poisson no homogéneo con picos a las 09:00 y 17:00, preparación max(5, N(12, 3²)) min y ubicaciones uniformes en un polígono de 8.4 km² del centro.
  - Se incluyen ya generadas porque el flujo de números aleatorios de NumPy puede cambiar entre versiones. Si falta el CSV de una semilla, `run_experiments.py` lo regenera.
  - `synthetic_lapaz_orders_limited.csv` es una copia de la semilla 2025 y es la instancia por defecto de `--csv`.
- **`data/la_paz_restaurants.geojson`:** 25 restaurantes de OpenStreetMap. El generador solo usa su número; las ubicaciones se muestrean en el polígono.
- **Red vial** (`osrm_data/bcs-latest.osrm*`, 24 archivos, 138 MB): extracto de OpenStreetMap de Baja California Sur con fecha de corte de diciembre de 2025.
  - Se preprocesó con el perfil `car.lua` y *Contraction Hierarchies* (`osrm-extract` y `osrm-contract`).
  - El archivo base `bcs-latest.osrm` lleva la huella 5.26.0 y los demás la 5.27.1; `osrm-routed` 5.27.1 los carga sin cambios.
  - El `.pbf` original no se conserva. Estos archivos son el insumo exacto de las corridas y no deben regenerarse si se quieren rutas idénticas.

**Otra ciudad.** Con un extracto `.osm.pbf` propio:

```bash
docker run --rm -v "$PWD/osrm_otra:/data" ghcr.io/project-osrm/osrm-backend:v5.27.1 osrm-extract -p /opt/car.lua /data/ciudad.osm.pbf
docker run --rm -v "$PWD/osrm_otra:/data" ghcr.io/project-osrm/osrm-backend:v5.27.1 osrm-contract /data/ciudad.osrm
```

Después cambie el volumen y el archivo del servicio `osrm` en `docker-compose.yml`. También hay que ajustar el polígono y el GeoJSON de `scripts/make_synth_orders.py` para generar instancias en la nueva zona.

## Estructura

```
src/          simulador: main.py (bucle por épocas), bundling.py, asignaciontentativa.py,
              schedule.py (tiempos de ruta), getrouteOSMR.py (cliente OSRM), synth_loader.py, config.py
scripts/      run_experiments.py, statistical_analysis.py, plot_results.py, check_results.py,
              circuity.py, make_synth_orders.py, paper_tables.py
data/         instancias sintéticas y restaurantes de OpenStreetMap
osrm_data/    red vial preprocesada para OSRM 5.27.1 (CH)
results/      corridas de referencia del artículo y circuidad
reproduce.sh  objetivos de reproducción (ver arriba)
```

## Sin Docker

Requiere Python 3.11 y un servidor OSRM 5.27.1, por ejemplo el binario oficial `osrm-routed` de la versión 5.27.1:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
osrm-routed --algorithm ch --port 5000 osrm_data/bcs-latest.osrm &
bash reproduce.sh smoke
```

## Notas de reproducibilidad

- **El simulador es determinista.** Con la misma instancia, la misma versión de OSRM, los mismos datos y las versiones de `requirements.txt`, cada corrida produce los mismos CSV.
- **Origen de las corridas de referencia:** las corridas con OSRM se generaron con el binario oficial `osrm-routed` 5.27.1 para macOS arm64 sobre estos mismos archivos. En Docker (Linux arm64, OSRM 5.27.1) se obtuvieron los mismos CSV byte a byte.
- **Controles euclidianos en otra plataforma:** las órdenes salen idénticas, pero la distancia y el tiempo de manejo de los repartidores pueden variar en el último dígito (diferencia relativa ≈ 1e-13). Se debe a que la distancia Haversine se calcula con la librería matemática del sistema. `compare` reporta esos archivos como iguales salvo redondeo. Con OSRM no ocurre, porque las distancias las calcula el servidor.
- **Prueba de Wilcoxon por orden** (`statistical_tests.csv`): entre plataformas, el estadístico W puede variar en una unidad por empates a nivel de punto flotante; el p-valor no cambia. Las pruebas por semilla, que son las que usa el artículo, salen idénticas.
- **Instancias:** con las versiones de `requirements.txt`, `make_synth_orders.py` regenera byte a byte los CSV de `data/`.
- **Columnas que cambian entre corridas:** `FCFS Time (s)` y `RH Time (s)` de `experiment_comparison.csv` dependen del equipo, y valen 0 cuando la corrida se analiza con `--analyze-only`. Las fechas de `experiment_metadata.json` y de los PDF de las figuras también cambian. Por eso `compare` solo compara los CSV por semilla.
- **Mapas:** cada corrida reescribe los mapas de ejemplo en `results/maps/`; no se versionan.

## Licencia

- El código se distribuye bajo la licencia MIT ([LICENSE](LICENSE)).
- `osrm_data/` y `data/la_paz_restaurants.geojson` derivan de OpenStreetMap y se distribuyen bajo la ODbL 1.0, © OpenStreetMap contributors ([DATA_LICENSE.md](DATA_LICENSE.md)).

## Cómo citar

Sánchez Martínez, A. J. M. (2026). *Logística de última milla en redes viales reales: MDRP reproducible en La Paz, B.C.S.* Artículo enviado a RIIM (en revisión). Los metadatos de cita están en [CITATION.cff](CITATION.cff).

Reyes, D., Erera, A., Savelsbergh, M., Sahasrabudhe, S. y O'Neil, R. (2018). *The Meal Delivery Routing Problem*. Optimization Online.

**Autor:** Alan José Marcos Sánchez Martínez, Tecnológico Nacional de México / Instituto Tecnológico de La Paz.
