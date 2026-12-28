# Gridiron Intelligence | NFL Team-Game Performance
**Data analytics and machine learning · 2025 season**

The project investigates recurring performance profiles in NFL team-game observations using offensive efficiency, defensive effectiveness and play-calling tendencies.

- 544 regular-season team-game observations across 32 teams, plus 26 held-out playoff observations.
- Ten standardized features, seven retained principal components and K-means clustering with alternative cluster counts and Ward hierarchical sensitivity checks.
- Two descriptive profiles: high-execution games and offensive-struggle games. The best silhouette score was about 0.154, indicating substantial overlap rather than rigid groups.
- The model describes performances, not permanent team identities or predictive guarantees.

![PCA cumulative variance](figures/pca-variance.jpg)
![K-means silhouette comparison](figures/silhouette.jpg)
![PCA team-game cluster profiles](figures/cluster-profiles.jpg)

## Run
From this folder install `pip install -r requirements.txt` and open [gridiron-intelligence.ipynb](gridiron-intelligence.ipynb) with Jupyter. The public CSV sample is included under [data/](data/), with original [attribution](data/ATTRIBUTION.txt) and [data dictionary](data/DATA_DICTIONARY.md). The notebook includes the original analysis and dashboard-generation code, with the embedded data moved to ordinary files.

Source: Sports Data Depot free 2025 sample, derived from nflverse data (CC BY 4.0); see attribution. This project is not affiliated with the NFL.
