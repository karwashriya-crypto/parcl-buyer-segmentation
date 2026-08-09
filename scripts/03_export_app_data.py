"""
Step: Export supporting datasets for the Streamlit dashboard
- properties_clean.csv: cleaned properties (parsed price & date)
- properties_with_segment.csv: sold properties joined to each client's segment
"""
import pandas as pd

props = pd.read_csv('/home/claude/parcl_project/data/properties.csv')
clustered = pd.read_csv('/home/claude/parcl_project/data/clients_clustered.csv')

props['sale_price_clean'] = (
    props['sale_price'].astype(str).str.replace(r'[\$,]', '', regex=True).astype(float)
)
props['transaction_date_clean'] = pd.to_datetime(props['transaction_date'], format='mixed')
props['transaction_month'] = props['transaction_date_clean'].dt.to_period('M').astype(str)

props.to_csv('/home/claude/parcl_project/streamlit_app/data/properties_clean.csv', index=False)

sold = props[props['listing_status'] == 'Sold'].copy()
seg_cols = ['client_id', 'segment_name', 'cluster_kmeans', 'country', 'region',
            'client_type', 'acquisition_purpose', 'loan_applied', 'referral_channel']
merged = sold.merge(clustered[seg_cols], left_on='client_ref', right_on='client_id', how='left')
merged = merged.drop(columns=['client_id'])
merged.to_csv('/home/claude/parcl_project/streamlit_app/data/properties_with_segment.csv', index=False)

print("properties_clean.csv:", props.shape)
print("properties_with_segment.csv:", merged.shape)
print("Any unmatched segments:", merged['segment_name'].isna().sum())

# copy clients_clustered too for the app's data folder
clustered.to_csv('/home/claude/parcl_project/streamlit_app/data/clients_clustered.csv', index=False)
print("Copied clients_clustered.csv to streamlit_app/data/")
