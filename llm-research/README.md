# Evolution of Open-Weight Large Language Models
**Independent study · University of Washington Bothell · December 2026**

## Research question
How have architecture, parameter size and reported context length changed in open-weight language model repositories, and which technical characteristics tend to occur together?

## Scale and approach
- Analyzed 8,431 curated Hugging Face repository records across 50 fields and used a 120-entry literature catalog as a starting point.
- Applied multiple correspondence analysis (MCA) to five categorical features and K-means clustering to 6,526 complete records; evaluated a baseline of eight profiles.
- Compared alternative cluster counts, hierarchical clustering and feature sensitivity; produced a 16-page research paper.
- Python, pandas, NumPy, matplotlib, scikit-learn, SciPy and Google Colab.

[Read the final research paper (PDF)](research-paper.pdf)

## Selected findings
Among records with known expert structure, mixture-of-experts representation rose from 7.8% in 2024 to 33.3% in 2026. Median reported context length rose from 8,192 to 131,072 positions. Profiles are sensitive to feature selection, particularly licensing, and metadata cannot establish comparative model quality or inference efficiency.

![Model architecture trends](figures/architecture-trends.jpg)
![MCA category map](figures/mca-category-map.jpg)
![Cluster map](figures/cluster-map.jpg)

## Reproduction
Install dependencies using `pip install -r requirements.txt`. Open [llm-analysis.ipynb](llm-analysis.ipynb) with Jupyter or Colab, using the dataset instructions in [data/README.md](data/README.md), or run `python llm_analysis.py data/open_weight_llms.csv figures_generated` with the authorized CSV. The portfolio notebook is a data-redacted version of the original submitted notebook. Saved result images are from the original analysis; this repository does not include the professor-provided raw dataset.
