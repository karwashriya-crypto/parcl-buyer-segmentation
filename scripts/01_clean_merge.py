"""
Step 1: Data Cleaning + Client-Level Feature Engineering
Machine Learning based Buyer Segmentation and Investment Profiling
"""
import pandas as pd
import numpy as np

# ---------- Load ----------
clients = pd.read_csv('/home/claude/parcl_project/data/clients.csv')
props = pd.read_csv('/home/claude/parcl_project/data/properties.csv')

print("Raw shapes:", clients.shape, props.shape)

# ---------- Clean properties ----------
props['sale_price_clean'] = (
    props['sale_price'].astype(str).str.replace(r'[\$,]', '', regex=True).astype(float)
)
props['transaction_date_clean'] = pd.to_datetime(props['transaction_date'], format='mixed', dayfirst=False)

# ---------- Clean clients ----------
clients['dob_clean'] = pd.to_datetime(clients['date_of_birth'], format='mixed', dayfirst=False)
# reference date = most recent transaction in the dataset
ref_date = props['transaction_date_clean'].max()
clients['age'] = ((ref_date - clients['dob_clean']).dt.days / 365.25).round().astype(int)

# drop duplicates
clients = clients.drop_duplicates(subset='client_id')
props = props.drop_duplicates(subset='listing_id')

print("Age range:", clients['age'].min(), clients['age'].max())
print("Reference date used for age calc:", ref_date.date())

# ---------- Client-level transaction aggregation (Sold properties only) ----------
sold = props[props['listing_status'] == 'Sold'].copy()

agg = sold.groupby('client_ref').agg(
    num_properties=('listing_id', 'count'),
    total_spend=('sale_price_clean', 'sum'),
    avg_price=('sale_price_clean', 'mean'),
    max_price=('sale_price_clean', 'max'),
    avg_floor_area=('floor_area_sqft', 'mean'),
    total_floor_area=('floor_area_sqft', 'sum'),
    num_towers=('tower_number', 'nunique'),
    first_purchase=('transaction_date_clean', 'min'),
    last_purchase=('transaction_date_clean', 'max'),
).reset_index()

# % apartment vs office
cat_pct = (
    sold.groupby('client_ref')['unit_category']
    .apply(lambda x: (x == 'Apartment').mean())
    .reset_index(name='pct_apartment')
)
agg = agg.merge(cat_pct, on='client_ref', how='left')

# repeat buyer flag & purchase span (days between first and last purchase)
agg['is_repeat_buyer'] = (agg['num_properties'] > 1).astype(int)
agg['purchase_span_days'] = (agg['last_purchase'] - agg['first_purchase']).dt.days

# ---------- Merge with client demographics ----------
df = clients.merge(agg, left_on='client_id', right_on='client_ref', how='left')

# clients with zero sold transactions (shouldn't exist per PRD, but guard anyway)
print("Clients with no sold transaction:", df['num_properties'].isna().sum())
df = df.dropna(subset=['num_properties']).copy()  # safety, expect 0 dropped

df['num_properties'] = df['num_properties'].astype(int)

df = df.drop(columns=['client_ref', 'dob_clean', 'first_purchase', 'last_purchase'])

print("\nFinal merged shape:", df.shape)
print(df.dtypes)
df.to_csv('/home/claude/parcl_project/data/clients_master.csv', index=False)
print("\nSaved -> data/clients_master.csv")
print(df.head())
