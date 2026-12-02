# Elevator Trip Analysis — Floor Detection by Clustering

Data analysis of elevator trip measurements (December 2024). The goal is to **automatically work out how many floors each elevator trip covered**, and to **calibrate the real inter-floor distance** of each installation, using only the travel distance measured by an IoT sensor.

![Clustering result for System 1_2](system_1_2.png)

## The problem

An IoT device mounted on the elevator car records the signed distance of every trip, where the sign gives the direction (up or down). To turn that into floors travelled, you need to know the distance between floors. The nominal value configured for each installation (2.7–3.5 m) is often inaccurate, and real floors are not always evenly spaced, for example a taller ground floor. Dividing by a wrong constant gives drifting, mislabelled trips.

## Approach

For each elevator system:

1. **Data preparation**: `csv_converter.py` pulls the `dist (m)` and `floors` columns from the Excel exports (`*_dist` sheet) and saves them as CSV.
2. **Informed k-means initialisation**: the centroids start at the trip lengths you would expect with the nominal floor height, `±1·h, ±2·h, … ±(n−1)·h`, for `k = 2·(n_floors − 1)` clusters (all possible up and down trips).
3. **Iterative calibration**: k-means (`scipy.cluster.vq.kmeans2`) is run 10 times on random sub-samples of a training split. Each time, the gaps between neighbouring centroids give a new mean floor height, which then seeds the next run. The result is a **corrected floor height** and a **correction factor** against the nominal value.
4. **Labelling**: the final reference levels are the midpoint between the clustering centroids and an evenly spaced floor grid. Each trip is assigned to the nearest level (`vq`), which gives its floor count (−n … +n).
5. **Validation**: the clustering labels are compared with a direct algorithmic classification (distance ÷ corrected floor height). The script reports the **concordance (%)** between the two methods.
6. **Visualisation**: a scatter of all trips with the uniformly spaced floor levels, the clustering centroids and the interpolated decision levels.

Example output table (System 1_2, 1,534 trips):

![Labelled trips](table_adjusted.png)

## Systems analysed

| System | Floors (incl. ground) | Nominal floor height |
|--------|----------------------:|---------------------:|
| 1_1    | 3                     | 2.9 m                |
| 1_2    | 7                     | 2.7 m                |
| 1_5    | 5                     | 3.5 m                |
| 1_6    | 4                     | 2.7 m                |
| 1_7    | 3                     | 2.7 m                |

A result plot for each system is saved as `system_<id>.png`.

## Project structure

```
ANALISI_DATI_DICEMBRE_2024/
├── floor_clustering.py     # main analysis: calibration, labelling, concordance, plots
├── csv_converter.py        # Excel → CSV export of the distance/floor columns
├── auxiliary.py            # sigmoid mapping sketch (distance → floors)
├── excel/                  # raw Excel exports per system
├── csv/                    # extracted CSV data per system
├── system_1_*.png          # clustering plots per system
└── table_adjusted.png      # sample of the labelled output
```

## How to run

```bash
pip install pandas numpy scipy matplotlib openpyxl
python floor_clustering.py
```

Choose the installation by setting `SYSTEM` at the top of `floor_clustering.py` (`'1_1'`, `'1_2'`, `'1_5'`, `'1_6'` or `'1_7'`).

## Tech stack

Python · pandas · NumPy · SciPy (k-means, vector quantisation) · Matplotlib

## Author

**Radosław Lech** — work carried out at IoTSafe
