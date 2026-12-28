# Mount Rainier Landslide Vulnerability Assessment
**ArcGIS Pro · spatial analysis · team GIS project**

Research question: How do slope steepness and trail proximity relate to landslide vulnerability within Mount Rainier National Park?

- Collected a USGS approximately 10 m DEM, NPS park boundary and trail data, and Washington Geological Survey landslide inventory.
- Clipped and aligned spatial layers, derived slope and hillshade, created trail buffers, reclassified risk layers and combined them in a weighted overlay.
- Compared high-risk areas against known landslide locations. Steep slopes were the strongest modeled indicator; several high-risk clusters overlapped mountainous terrain and known inventory locations.

![Original project map 1](figures/map-1.jpg)
![Original project map 2](figures/map-2.jpg)

**Limitations:** An exploratory relative susceptibility model, not a validated probability forecast or safety map. Precipitation, soils and geologic detail were not included. The original ArcGIS project file depends on local geodatabases and is not portable with the files available, so the public version contains the methodology and original map outputs rather than a runnable ArcGIS package.
