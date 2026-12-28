# U.S. Airport Network Analysis
**R · igraph · graph theory**

The December 2010 USairports dataset contains 755 nodes and 23,473 directed carrier-route-aircraft edges before simplification. These are raw graph counts, not unique flight connections.

The analysis simplifies the directed multigraph into a graph of distinct airport connections, isolates its largest component, computes degree, two-step reach, betweenness and PageRank, and compares the resulting hub rankings and network visualizations.

Run `Rscript airport_analysis.R` after installing `igraph` and `igraphdata`. The script prints graph and ranking summaries and exports a CSV and PNG to `output/`. This is a condensed portfolio adaptation of the completed network-analysis course exercise.

Dataset documentation: [igraphdata USairports](https://igraph.r-universe.dev/igraphdata/doc/page/USairports).
