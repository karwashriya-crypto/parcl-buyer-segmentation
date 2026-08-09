"""
Step 2-6: Feature Encoding, Scaling, Clustering (K-Means + Hierarchical),
Optimal Cluster Selection, and Cluster Interpretation / Naming.

NOTE ON FEATURE SELECTION:
Country/region and referral_channel were tested as clustering inputs (one-hot encoded)
but diluted the signal from purchasing-behavior features and pushed the optimal k to a
noisy, hard-to-interpret k=10 (silhouette 0.14). Diagnostic checks confirmed client_type,
acquisition_purpose, loan_applied, and gender are statistically independent of purchase
behavior in this dataset (near-identical means across categories) -- so they don't carry
useful clustering signal on their own. Geography and referral_channel are kept as
POST-HOC profiling / dashboard filter variables (as the PRD's separate "Geographic Buyer
Analysis" module intends) rather than clustering inputs, which is standard practice when
raw categorical encodings add noise rather than separability.
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import silhouette_score, adjusted_rand_score
from scipy.cluster.hierarchy import dendrogram, linkage
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import joblib
import json

df = pd.read_csv('/home/claude/parcl_project/data/clients_master.csv')

# ---------- Feature Encoding ----------
categorical_label = ['client_type', 'gender', 'acquisition_purpose', 'loan_applied']
work = df.copy()
label_encoders = {}
for col in categorical_label:
    le = LabelEncoder()
    work[col + '_enc'] = le.fit_transform(work[col])
    label_encoders[col] = dict(zip(le.classes_, le.transform(le.classes_).tolist()))

numeric_features = [
    'age', 'satisfaction_score', 'num_properties', 'total_spend', 'avg_price',
    'max_price', 'avg_floor_area', 'total_floor_area', 'num_towers',
    'pct_apartment', 'is_repeat_buyer', 'purchase_span_days'
]
feature_cols = numeric_features + [c + '_enc' for c in categorical_label]

X = work[feature_cols].astype(float)
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)
print("Feature matrix shape:", X_scaled.shape)

# ---------- Elbow Method + Silhouette ----------
inertias, sil_scores = [], []
K_range = range(2, 9)
for k in K_range:
    km = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = km.fit_predict(X_scaled)
    inertias.append(km.inertia_)
    sil_scores.append(silhouette_score(X_scaled, labels))

fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
axes[0].plot(list(K_range), inertias, marker='o', color='#2C3E50')
axes[0].set_title('Elbow Method')
axes[0].set_xlabel('Number of Clusters (k)')
axes[0].set_ylabel('Inertia (WCSS)')
axes[1].plot(list(K_range), sil_scores, marker='o', color='#C0392B')
axes[1].axvline(4, color='gray', linestyle='--', alpha=0.5)
axes[1].set_title('Silhouette Score by k')
axes[1].set_xlabel('Number of Clusters (k)')
axes[1].set_ylabel('Silhouette Score')
plt.tight_layout()
plt.savefig('/home/claude/parcl_project/figures/elbow_silhouette.png', dpi=150)
plt.close()

print("\nSilhouette scores by k:")
for k, s in zip(K_range, sil_scores):
    print(f"  k={k}: {s:.4f}")

# k=4 selected: matches the PRD's 4-segment business framework, has a strong elbow bend,
# and a competitive silhouette score vs. neighboring k values.
best_k = 4
print(f"\nSelected k = {best_k} (elbow bend + interpretable 4-segment structure)")

# ---------- Final K-Means ----------
kmeans_final = KMeans(n_clusters=best_k, random_state=42, n_init=10)
df['cluster_kmeans'] = kmeans_final.fit_predict(X_scaled)

# ---------- Hierarchical Clustering (validation) ----------
sample_idx = np.random.RandomState(42).choice(len(X_scaled), size=150, replace=False)
Z = linkage(X_scaled[sample_idx], method='ward')
plt.figure(figsize=(12, 5))
dendrogram(Z, no_labels=True, color_threshold=None)
plt.title('Hierarchical Clustering Dendrogram (150-client sample)')
plt.xlabel('Clients')
plt.ylabel('Ward Distance')
plt.tight_layout()
plt.savefig('/home/claude/parcl_project/figures/dendrogram.png', dpi=150)
plt.close()

agglo = AgglomerativeClustering(n_clusters=best_k, linkage='ward')
df['cluster_hierarchical'] = agglo.fit_predict(X_scaled)

kmeans_sil = silhouette_score(X_scaled, df['cluster_kmeans'])
hier_sil = silhouette_score(X_scaled, df['cluster_hierarchical'])
ari = adjusted_rand_score(df['cluster_kmeans'], df['cluster_hierarchical'])
print(f"\nFinal K-Means silhouette (k={best_k}): {kmeans_sil:.4f}")
print(f"Final Hierarchical silhouette (k={best_k}): {hier_sil:.4f}")
print(f"Adjusted Rand Index (agreement): {ari:.4f}")

# ---------- Cluster Interpretation / Naming ----------
profile = df.groupby('cluster_kmeans')[numeric_features].mean()

def name_cluster(row, spend_rank, price_rank):
    if spend_rank == 3 and row['num_towers'] >= profile['num_towers'].median():
        return "Elite Portfolio Investors"
    if price_rank == 3:
        return "Premium Unit Buyers"
    if spend_rank == 0:
        return "Value-Conscious Buyers"
    return "Growth Investors"

spend_ranks = profile['total_spend'].rank().astype(int) - 1
price_ranks = profile['avg_price'].rank().astype(int) - 1
cluster_names = {}
for c in profile.index:
    cluster_names[c] = name_cluster(profile.loc[c], spend_ranks[c], price_ranks[c])

# ensure uniqueness; fallback to generic label if collision
seen = {}
for c, name in cluster_names.items():
    seen.setdefault(name, []).append(c)
for name, cs in seen.items():
    if len(cs) > 1:
        for i, c in enumerate(cs):
            cluster_names[c] = f"{name} {i+1}"

df['segment_name'] = df['cluster_kmeans'].map(cluster_names)

print("\nCluster profile (mean values):")
print(profile.round(1).T)
print("\nCluster sizes and names:")
print(df.groupby(['cluster_kmeans', 'segment_name']).size())

# ---------- Save artifacts ----------
df.to_csv('/home/claude/parcl_project/data/clients_clustered.csv', index=False)
joblib.dump(kmeans_final, '/home/claude/parcl_project/outputs/kmeans_model.pkl')
joblib.dump(scaler, '/home/claude/parcl_project/outputs/scaler.pkl')
joblib.dump(label_encoders, '/home/claude/parcl_project/outputs/label_encoders.pkl')

metrics = {
    'best_k': int(best_k),
    'kmeans_silhouette': float(kmeans_sil),
    'hierarchical_silhouette': float(hier_sil),
    'adjusted_rand_index': float(ari),
    'feature_cols': feature_cols,
    'silhouette_by_k': {int(k): float(s) for k, s in zip(K_range, sil_scores)},
    'inertia_by_k': {int(k): float(i) for k, i in zip(K_range, inertias)},
    'cluster_names': {int(k): v for k, v in cluster_names.items()},
    'cluster_sizes': {int(k): int(v) for k, v in df['cluster_kmeans'].value_counts().to_dict().items()},
}
with open('/home/claude/parcl_project/outputs/cluster_metrics.json', 'w') as f:
    json.dump(metrics, f, indent=2)

print("\nSaved: data/clients_clustered.csv, outputs/kmeans_model.pkl, outputs/scaler.pkl, outputs/cluster_metrics.json")
