# Final Report - Telangana Ration Shop Clustering
Data used: January 2023 to May 2025

## 1. Summary
* I grouped **17,335 Fair Price Shops** in 33 districts into **4 behaviour types** (K-Means) and found **185 unusual shops** (1.1%) with DBSCAN.
* **Portability** (people collecting ration from a shop that is not their home shop) grew from 33.8% to 37.5% of all transactions (January to May, 2023 vs 2025).
* The **Portability Hubs** cluster (1,188 shops, all in the Hyderabad area) has 77% portability.
* The 185 unusual shops are the first ones to check: their utilization is low, their portability is high and their monthly activity is very unstable.

## 2. Data and what I did
* **Data:** Telangana Open Data Portal: FP shop-wise transactions, card status data and FPS latitude/longitude, 2023 to May 2025.
* **Join:** transactions + card status on shopNo, distCode, month and year, then + locations on shopNo and distCode. 499,494 shop-months remain (154 of 499,648 transaction rows had no card status and were dropped).
* **Features (8):** average cards, average transactions, utilization ratio, portability share, rice per card, wheat share (commodity intensity), monthly volatility, yearly volatility.
* **Features used for clustering (5):** average cards, utilization ratio, portability share, wheat share, monthly volatility. The other three were almost copies of these (correlation above 0.8), so they were left out of the distance calculation but are shown in the profiles.
* **Scaling:** `StandardScaler`, after taking the log of the skewed features (cards, portability).
* **Models:** PCA (for plots), K-Means with k = 4 (chosen between 4 and 5 by the silhouette score) and DBSCAN (`min_samples` 12, `eps` 1.19 from the k-distance plot).

## 3. The 4 clusters (mean of the features)
| Cluster | Shops | Avg cards | Utilization | Portability | Wheat share | Monthly volatility | Urban shops |
|---|---|---|---|---|---|---|---|
| Small Low-Volume Shops | 8,829 (51%) | 432 | 79% | 8% | 0.0% | 0.05 | 5% |
| Typical Steady Shops | 6,479 (37%) | 575 | 91% | 45% | 0.1% | 0.08 | 8% |
| Portability Hubs | 1,188 (7%) | 942 | 98% | 77% | 12.1% | 0.13 | 100% |
| Volatile Shops | 839 (5%) | 472 | 54% | 51% | 0.5% | 0.34 | 10% |

## 4. Typical shops and outlier shops
* **Typical shops:** the Small Low-Volume and the Typical Steady shops (88% of all shops). They have a few hundred cards, a stable activity from month to month and a utilization of 79% to 91%.
* **Outlier shops:** the 185 DBSCAN noise shops (list in `reports/unusual_shops.csv`). Compared with normal shops they have a much lower utilization (0.57 vs 0.84), more portability (0.64 vs 0.28) and a far more unstable monthly activity (0.55 vs 0.07). 15% of the Volatile Shops are noise shops.

## 5. Evaluation
| Metric | Result |
|---|---|
| Silhouette score (k = 4) | 0.312 (k = 5: 0.284; k = 2: 0.555 but it only splits off the wheat shops) |
| Elbow curve | bends around k = 4 to 5 |
| Cluster purity (urban vs rural) | 0.941, baseline (all rural) 0.873 |
| DBSCAN noise | 185 shops (1.1%) |

The silhouette score is modest because shop behaviour changes gradually and does not form separate islands. The purity is only a little above the baseline and the gain comes almost completely from the Portability Hubs, which are 100% urban. The other clusters are 92% to 95% rural, so they are separated by behaviour and not by district type.

## 6. Findings from the EDA
* Portability grew in every year (33.8%, 35.5% and 37.5% of the transactions in January to May).
* Cards and transactions are strongly linked (correlation 0.88). The average shop serves 84% of its cards each month.
* Wheat is rare: only 7.6% of shop-months have wheat, almost all in Hyderabad, Medchal and Ranga Reddy.
* There is almost no seasonality: December (1.02) is the busiest and February (0.99) the quietest compared with an average month.

## 7. Recommendations
1. **Check the 185 unusual shops first** (`reports/unusual_shops.csv`) instead of checking all 17,000 shops.
2. **Plan stock for the Portability Hubs by the people who really visit**, not only by their registered cards.
3. **Look at the Volatile Shops** (utilization only 54%): they have a large gap between cards and transactions and an unstable month-to-month pattern.
4. **Compare a shop with its own cluster**, not with the state average, because the clusters have very different normal levels (for example 8% vs 77% portability).
5. **Repeat the clustering every year** to see how the portability policy changes the shop behaviour.

## 8. Limits
* The portal has no urban/rural column, so I treated Hyderabad, Medchal and Ranga Reddy as urban (my assumption).
* There are no confirmed problem cases, so the unusual shops cannot be checked for accuracy; they are only leads for a visit.
* 355 of the clustered shops (2%) have a missing or wrong GPS location and are not drawn on the maps.
* Data ends in May 2025; year comparisons use January to May.
