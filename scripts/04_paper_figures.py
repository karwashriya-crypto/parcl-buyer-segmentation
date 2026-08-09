"""
Generate static figures for the research paper.
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

sns.set_style('whitegrid')
FIGDIR = '/home/claude/parcl_project/figures'

df = pd.read_csv('/home/claude/parcl_project/data/clients_clustered.csv')

SEGMENT_COLORS = {
    "Elite Portfolio Investors": "#B8860B",
    "Growth Investors": "#2E86AB",
    "Premium Unit Buyers": "#7B2D8B",
    "Value-Conscious Buyers": "#3A9679",
}
seg_order = ["Value-Conscious Buyers", "Premium Unit Buyers", "Growth Investors", "Elite Portfolio Investors"]

# 1. Segment distribution
fig, ax = plt.subplots(figsize=(8, 5))
counts = df['segment_name'].value_counts().reindex(seg_order)
bars = ax.bar(counts.index, counts.values, color=[SEGMENT_COLORS[s] for s in counts.index])
ax.bar_label(bars, padding=3)
ax.set_ylabel('Number of Clients')
ax.set_title('Client Distribution Across Buyer Segments')
plt.xticks(rotation=15, ha='right')
plt.tight_layout()
plt.savefig(f'{FIGDIR}/01_segment_distribution.png', dpi=150)
plt.close()

# 2. Segment profile comparison (grouped bar, normalized)
profile_features = ['num_properties', 'total_spend', 'avg_price', 'num_towers', 'satisfaction_score']
profile = df.groupby('segment_name')[profile_features].mean().reindex(seg_order)
norm = (profile - profile.min()) / (profile.max() - profile.min())
fig, ax = plt.subplots(figsize=(10, 5.5))
x = np.arange(len(profile_features))
width = 0.2
for i, seg in enumerate(seg_order):
    ax.bar(x + i * width, norm.loc[seg], width, label=seg, color=SEGMENT_COLORS[seg])
ax.set_xticks(x + width * 1.5)
ax.set_xticklabels(['# Properties', 'Total Spend', 'Avg Price', '# Towers', 'Satisfaction'])
ax.set_ylabel('Normalized Score (0-1)')
ax.set_title('Segment Profile Comparison (Normalized)')
ax.legend(bbox_to_anchor=(1.02, 1), loc='upper left', fontsize=8)
plt.tight_layout()
plt.savefig(f'{FIGDIR}/02_segment_profile_comparison.png', dpi=150)
plt.close()

# 3. Total spend distribution by segment (boxplot)
fig, ax = plt.subplots(figsize=(8, 5))
sns.boxplot(data=df, x='segment_name', y='total_spend', order=seg_order,
            palette=SEGMENT_COLORS, ax=ax)
ax.set_ylabel('Total Spend ($)')
ax.set_xlabel('')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'${v/1e6:.1f}M'))
ax.set_title('Total Spend Distribution by Segment')
plt.xticks(rotation=15, ha='right')
plt.tight_layout()
plt.savefig(f'{FIGDIR}/03_spend_by_segment.png', dpi=150)
plt.close()

# 4. Country distribution (top 10)
fig, ax = plt.subplots(figsize=(8, 5))
country_counts = df['country'].value_counts().head(10)
ax.barh(country_counts.index[::-1], country_counts.values[::-1], color='#2E86AB')
ax.set_xlabel('Number of Clients')
ax.set_title('Top 10 Client Countries')
plt.tight_layout()
plt.savefig(f'{FIGDIR}/04_country_distribution.png', dpi=150)
plt.close()

# 5. Correlation heatmap of numeric features
num_cols = ['age', 'satisfaction_score', 'num_properties', 'total_spend', 'avg_price',
            'max_price', 'avg_floor_area', 'num_towers', 'purchase_span_days']
corr = df[num_cols].corr()
fig, ax = plt.subplots(figsize=(8, 6.5))
sns.heatmap(corr, annot=True, fmt='.2f', cmap='RdBu_r', center=0, ax=ax,
            cbar_kws={'label': 'Correlation'})
ax.set_title('Correlation Matrix of Purchase Behavior Features')
plt.tight_layout()
plt.savefig(f'{FIGDIR}/05_correlation_heatmap.png', dpi=150)
plt.close()

# 6. Demographic independence check (grouped bar: total_spend by categorical fields)
fig, axes = plt.subplots(1, 3, figsize=(13, 4))
for ax, col in zip(axes, ['client_type', 'acquisition_purpose', 'loan_applied']):
    grp = df.groupby(col)['total_spend'].mean()
    ax.bar(grp.index, grp.values, color=['#2E86AB', '#B8860B'])
    ax.set_title(f'Avg Spend by {col}')
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f'${v/1e6:.2f}M'))
plt.tight_layout()
plt.savefig(f'{FIGDIR}/06_demographic_independence.png', dpi=150)
plt.close()

# 7. Geographic spend map data (bar since choropleth needs plotly/kaleido - keep static bar for doc)
fig, ax = plt.subplots(figsize=(8, 5))
country_spend = df.groupby('country')['total_spend'].sum().sort_values(ascending=False).head(10)
ax.bar(country_spend.index, country_spend.values / 1e6, color='#3A9679')
ax.set_ylabel('Total Spend ($M)')
ax.set_title('Total Portfolio Value by Country (Top 10)')
plt.xticks(rotation=30, ha='right')
plt.tight_layout()
plt.savefig(f'{FIGDIR}/07_spend_by_country.png', dpi=150)
plt.close()

print("All figures generated in", FIGDIR)
import os
for f in sorted(os.listdir(FIGDIR)):
    print(' -', f)
