# Machine Learning based Buyer Segmentation and Investment Profiling for Real Estate Market Intelligence

Unified Mentor data science project, built for **Parcl Co. Limited**. Segments Parcl's
2,000 property buyers into behavioral clusters using K-Means (validated with Hierarchical
clustering) and surfaces the results in an interactive Streamlit dashboard.

**Live app:** _add your deployed Streamlit Cloud link here after deploying_
**Research paper:** _add your paper link here_

## Repo structure

```
├── app.py                  # Streamlit dashboard (entry point for deployment)
├── requirements.txt        # Python dependencies for the app
├── data/
│   ├── clients.csv                  # raw client data (2,000 records)
│   ├── properties.csv               # raw property listing data (10,000 records)
│   ├── clients_clustered.csv        # cleaned, feature-engineered, clustered client data
│   ├── properties_clean.csv         # cleaned property data
│   └── properties_with_segment.csv  # sold properties joined to buyer segment
├── scripts/
│   ├── 01_clean_merge.py            # data cleaning + client-level feature engineering
│   ├── 02_clustering.py             # encoding, scaling, K-Means + Hierarchical clustering
│   ├── 03_export_app_data.py        # exports data used by the Streamlit app
│   ├── 04_paper_figures.py          # generates the static figures used in the research paper
│   └── 05_build_paper.js            # generates the research paper .docx
├── figures/                 # all charts used in the research paper
└── models/
    ├── kmeans_model.pkl             # trained K-Means model
    ├── scaler.pkl                   # fitted StandardScaler
    ├── label_encoders.pkl           # fitted LabelEncoders
    └── cluster_metrics.json         # silhouette scores, cluster sizes, cluster names
```

## Run the dashboard locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy

Push this repo to GitHub (public), then deploy on [share.streamlit.io](https://share.streamlit.io)
with the main file path set to `app.py`.

## Methodology summary

Client and property records were cleaned and aggregated to the client level (spend,
property count, price per unit, towers purchased, purchase span, etc.), scaled with
`StandardScaler`, and clustered with K-Means (k=4, chosen via elbow + silhouette
analysis). Hierarchical clustering was run in parallel to validate the K-Means result.
Full methodology, diagnostics, and business recommendations are in the research paper.
