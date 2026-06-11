"""
02_preprocess.py -- Filter data and build train/test sets
"""
import pandas as pd, numpy as np, pickle, os
from surprise import Dataset, Reader
from surprise.model_selection import train_test_split as s_split

os.makedirs('../models', exist_ok=True)
os.makedirs('../results', exist_ok=True)

df = pd.read_csv('data/netflix_sample.csv')
print(f"Raw: {len(df):,} ratings | {df['user_id'].nunique():,} users | {df['movie_id'].nunique():,} movies")

# Filter: users with >=20 ratings AND movies with >=50 ratings
# Ensures enough signal for collaborative filtering
uc = df['user_id'].value_counts()
mc = df['movie_id'].value_counts()
df_f = df[df['user_id'].isin(uc[uc>=20].index) & df['movie_id'].isin(mc[mc>=50].index)].copy()
df_f.reset_index(drop=True, inplace=True)

print(f"Filtered: {len(df_f):,} ratings | {df_f['user_id'].nunique():,} users | {df_f['movie_id'].nunique():,} movies")

reader   = Reader(rating_scale=(1,5))
data     = Dataset.load_from_df(df_f[['user_id','movie_id','rating']], reader)
trainset, testset = s_split(data, test_size=0.2, random_state=42)

print(f"Train: {trainset.n_ratings:,} | Test: {len(testset):,}")

df_f.to_csv('data/netflix_filtered.csv', index=False)
with open('models/trainset.pkl','wb') as f: pickle.dump(trainset, f)
with open('models/testset.pkl', 'wb') as f: pickle.dump(testset,  f)
with open('models/data.pkl',    'wb') as f: pickle.dump(data,     f)
print("Saved. Preprocessing done.")
