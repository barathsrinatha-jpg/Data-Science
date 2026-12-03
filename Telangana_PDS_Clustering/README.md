# Telangana PDS Analytics: Shop Performance Clustering and Anomaly Profiling

This project looks at about 17,000 Fair Price Shops (ration shops) of the Telangana Public Distribution System.
I join three open datasets (transactions, ration card status, shop locations) for 2023 to May 2025, explore them,
group the shops into behaviour types with **PCA and K-Means**, find unusual shops with **DBSCAN**, and show the results
in a **Streamlit** dashboard with a Folium map.

## Files

| File / folder | What it is |
|---|---|
| `Telangana_PDS_Clustering.ipynb` | The analysis: loading, joining, EDA, features, scaling, PCA, K-Means, DBSCAN, cluster profiles, purity, maps |
| `app.py` | Streamlit dashboard |
| `download_data.py` | Downloads the raw CSV files from the portal |
| `reports/Final_Report.md` | Final report: cluster insights and recommendations |
| `reports/cluster_profile.csv` | Mean of every feature for every cluster |
| `reports/unusual_shops.csv` | The unusual shops found by DBSCAN |
| `data/processed/` | Results of the notebook, used by the dashboard |
| `charts/` | Charts saved by the notebook |
| `data/raw/` | Raw monthly files (not uploaded to GitHub, they are about 110 MB) |

## How to run

```bash
pip install -r requirements.txt
python download_data.py
jupyter notebook Telangana_PDS_Clustering.ipynb
streamlit run app.py
```

Run the notebook first (Kernel > Restart and Run All); the dashboard reads the files it saves.
The processed results are already in the repository, so `streamlit run app.py` also works without the download.

Data pages on the Telangana Open Data Portal:
[Transactions](https://data.telangana.gov.in/dataset/telangana-state-civil-supplies-distribution-fp-shop-wise-transactions-data),
[Card status](https://data.telangana.gov.in/dataset/telangana-state-civil-supplies-distribution-fair-price-shop-card-status-data),
[FPS locations](https://data.telangana.gov.in/dataset/telangana-state-civil-supplies-distribution-fair-price-shop-status-latitude-and-longitude).

## Steps

1. **Data:** a loop reads the monthly files into yearly tables and then into master tables; the three tables are joined on shopNo and distCode (and month and year).
2. **EDA:** growth of other shop transactions (portability), cards vs transactions, rice and wheat by district (histograms and boxplots), seasonality.
3. **Features:** utilization ratio, commodity intensity (wheat share), volatility (std over the months and over the years), average cards, portability share and more. Five features were chosen for the clustering because the others were almost copies of them.
4. **Models:** `StandardScaler`, PCA for the plots, K-Means (elbow curve and silhouette score, 4 clusters) and DBSCAN for the unusual shops.
5. **Cluster profiles and evaluation:** the mean of every feature per cluster, and the cluster purity against urban/rural.
6. **Maps:** a map coloured by cluster and a hotspot map for every cluster type in the notebook, and the Folium map in the dashboard.

## Results

| Result | Value |
|---|---|
| K-Means clusters | 4 (silhouette score 0.312) |
| Cluster purity (urban vs rural) | 0.941 (baseline 0.873) |
| Unusual shops found by DBSCAN | 185 (1.1%) |
| Portability share, January to May | 33.8% (2023), 35.5% (2024), 37.5% (2025) |

| Cluster | Shops | Avg cards | Utilization | Portability |
|---|---|---|---|---|
| Small Low-Volume Shops | 8,829 | 432 | 79% | 8% |
| Typical Steady Shops | 6,479 | 575 | 91% | 45% |
| Portability Hubs | 1,188 | 942 | 98% | 77% |
| Volatile Shops | 839 | 472 | 54% | 51% |

## Dashboard
* Filters: district and year (plus a box to show only the unusual shops)
* **Map:** the shops coloured by cluster ID (Folium)
* **Clusters:** shops per cluster, PCA plot and the profile of every cluster
* **Shop search:** enter a `shopNo` to compare the shop with the average of its cluster

## Limits
* The urban/rural label is my assumption (Hyderabad, Medchal and Ranga Reddy are urban).
* There are no confirmed problem cases, so the unusual shops are only leads for inspection.
* The silhouette score is modest; shop behaviour is a smooth spread rather than separate groups.
