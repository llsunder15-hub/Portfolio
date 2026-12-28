# Mount Rainier Landslide Vulnerability Assessment

**BIS 344 final project · ArcGIS Pro · Geographic information systems (GIS)**

**Collaborative project:** Lourdes Sunder and teammates; original map credits are retained.

## Research question

How do slope steepness and proximity to trails relate to landslide vulnerability within Mount Rainier National Park?

## Technical workflow

1. Integrated a roughly 10-meter resolution USGS digital elevation model (DEM), National Park Service park boundary and trail datasets, and the Washington Geological Survey landslide inventory.
2. Clipped and aligned spatial datasets to the park boundary.
3. Derived slope and hillshade rasters from elevation data.
4. Reclassified slope into five vulnerability categories and generated trail-distance buffer zones at 100, 250 and 500 meters.
5. Combined slope and trail proximity using a weighted raster overlay (70% slope, 30% trail proximity). Hillshade provided terrain context rather than an independent risk predictor.
6. Compared modeled vulnerability with documented landslide locations. Produced two map outputs, including a separate road-proximity visualization.

## Quantitative results

The final presentation reported the following exploratory results; the underlying geodatabases are not available to independently reproduce these percentages.

| Metric | Reported result |
|---|---|
| Park area scored 7–10 (high or very high vulnerability) | Approximately 23% |
| High-vulnerability areas within 500 m of a road or trail | Approximately 68% |
| DEM resolution | Approximately 10 m |
| Steep terrain associated with concentrated inventory locations | Slopes greater than 30° |

The presentation describes road and trail proximity together, whereas the documented final weighted model used trail proximity. A separate road-buffer map is included. The 68% statistic is retained as reported in the presentation, not represented as a verified trail-only result.

## Map outputs

![Original project map 1](figures/map-1.jpg)
![Original project map 2](figures/map-2.jpg)

## Findings and practical application

Steep slopes were the strongest modeled indicator. Mountainous terrain and known landslide inventory locations overlapped with several high-vulnerability areas. This analysis illustrates how GIS can support preliminary park infrastructure planning, visitor-access assessments, and further field investigation.

## Data sources

- US Geological Survey (USGS) — digital elevation model
- National Park Service (NPS) — park boundary and transportation features
- Washington Geological Survey — landslide inventory

## Limitations and future work

This is an exploratory relative susceptibility model, not a validated probability forecast or safety map. Precipitation, geology, soil and vegetation characteristics were not modeled. Proximity to roads or trails does not establish causation, and inventory coverage may be incomplete. Future work could add these variables, test alternative weights, and evaluate accuracy using independent landslide observations.

The original ArcGIS project file depends on local geodatabases and is not portable with the files available. The public version contains methodology and original map outputs rather than a runnable ArcGIS package.
