# Portfolio adaptation of BIS 411 airport-network analysis.
# Data: igraphdata::USairports (December 2010).
# install.packages(c("igraph", "igraphdata"))
library(igraph)
library(igraphdata)
set.seed(411)
data("USairports")
cat("Raw airports:", vcount(USairports), "| Raw carrier-route-aircraft edges:", ecount(USairports), "\n")
g <- simplify(as_undirected(USairports, mode="collapse",
  edge.attr.comb=list(Passengers="sum", .default="ignore")),
  remove.multiple=TRUE, remove.loops=TRUE,
  edge.attr.comb=list(Passengers="sum", .default="ignore"))
cc <- components(g)
g <- induced_subgraph(g, which(cc$membership == which.max(cc$csize)))
positions <- data.frame(airport=V(g)$name, degree=degree(g),
  reach_2=ego_size(g, order=2, mindist=1),
  betweenness=betweenness(g), pagerank=page_rank(g)$vector)
print(data.frame(nodes=vcount(g), edges=ecount(g), density=edge_density(g)))
for (m in names(positions)[-1]) {
  cat("\nTop 10:", m, "\n")
  print(head(positions[order(-positions[[m]]), c("airport", m)], 10))
}
print(cor(positions[, -1], method="spearman"))
dir.create("output", showWarnings=FALSE)
write.csv(positions, "output/airport_centrality.csv", row.names=FALSE)
layout <- layout_with_fr(g)
png("output/airport_centrality.png", width=1800, height=650, res=150)
par(mfrow=c(1, 3), mar=c(0, 0, 2, 0))
for (m in c("degree", "betweenness", "pagerank")) {
  x <- positions[[m]]
  sz <- if (max(x) > min(x)) 2 + 10*(x-min(x))/(max(x)-min(x)) else rep(4,length(x))
  plot(g, layout=layout, vertex.size=sz, vertex.label=NA,
       vertex.color="#307F99", vertex.frame.color=NA,
       edge.color=adjustcolor("gray60", alpha.f=.2), main=m)
}
dev.off()
