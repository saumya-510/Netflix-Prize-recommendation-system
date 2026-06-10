"""
05_recommend.py — Top-10 recommendations + success/failure analysis
"""
import pickle, json, os
import pandas as pd, numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from collections import defaultdict
import warnings; warnings.filterwarnings('ignore')

os.makedirs('../results', exist_ok=True)
os.makedirs('../plots', exist_ok=True)
PAL = ['#E50914','#4472C4','#70AD47','#ED7D31','#7030A0']

df     = pd.read_csv('data/netflix_filtered.csv')
movies = pd.read_csv('data/movies.csv', encoding='latin-1', header=None,
                     names=['movie_id','year','title'], on_bad_lines='skip')
with open('models/svd_model.pkl','rb') as f: svd = pickle.load(f)
with open('models/testset.pkl',  'rb') as f: testset = pickle.load(f)
with open('models/svd_preds.pkl','rb') as f: svd_preds = pickle.load(f)

all_movie_ids = df['movie_id'].unique().tolist()
uc = df['user_id'].value_counts()

# ── Core recommendation function ──────────────────────────
def get_top_n(model, user_id, df, all_movies, movies_df, n=10):
    rated  = set(df[df['user_id']==user_id]['movie_id'].values)
    unrated = [m for m in all_movies if m not in rated]
    preds  = [(m, model.predict(user_id, m).est) for m in unrated]
    preds.sort(key=lambda x: x[1], reverse=True)
    rows = []
    for mid, est in preds[:n]:
        info = movies_df[movies_df['movie_id']==mid]
        rows.append({
            'movie_id': mid,
            'title': info['title'].values[0] if len(info) else f'Movie {mid}',
            'year':  info['year'].values[0]  if len(info) else 'N/A',
            'predicted_rating': round(est, 2)
        })
    return pd.DataFrame(rows)

def get_history(user_id, df, movies_df, n=5):
    h = df[df['user_id']==user_id].merge(movies_df, on='movie_id', how='left')
    return h.nlargest(n, 'rating')[['title','year','rating']].reset_index(drop=True)

# ── Pick 3 interesting users ───────────────────────────────
power_users  = uc[uc >= 30].index.tolist()
sparse_users = uc[(uc >= 20) & (uc <= 22)].index.tolist()

sample_users = {
    'Power User A  (many ratings)' : power_users[0],
    'Power User B  (many ratings)' : power_users[5],
    'Sparse User   (few ratings)'  : sparse_users[0] if sparse_users else power_users[20],
}

print("="*65); print("TOP-10 RECOMMENDATIONS  (SVD Model)"); print("="*65)

all_recs = {}
for label, uid in sample_users.items():
    n_r = uc[uid]
    print(f"\n{'─'*65}")
    print(f"  {label}  |  User ID: {uid}  |  Total ratings: {n_r}")
    print(f"{'─'*65}")
    hist = get_history(uid, df, movies, n=5)
    print("  Their top-5 rated movies:")
    for _, row in hist.iterrows():
        stars = '★'*int(row['rating']) + '☆'*(5-int(row['rating']))
        title = str(row['title'])[:40] if pd.notna(row['title']) else 'Unknown'
        print(f"    {stars}  {title}  ({int(row['year']) if pd.notna(row['year']) else 'N/A'})")
    recs = get_top_n(svd, uid, df, all_movie_ids, movies, n=10)
    print(f"\n  Top-10 Recommendations:")
    for i, row in recs.iterrows():
        title = str(row['title'])[:40] if pd.notna(row['title']) else 'Unknown'
        print(f"    {i+1:2d}. {row['predicted_rating']:.2f}★  {title}  ({row['year']})")
    all_recs[label] = {
        'user_id': int(uid), 'n_ratings': int(n_r),
        'history': hist.fillna('N/A').to_dict('records'),
        'recommendations': recs.fillna('N/A').to_dict('records'),
    }

# ── Success/Failure analysis ───────────────────────────────
# Build test lookup
test_lookup = defaultdict(dict)
for uid, iid, true_r in testset:
    test_lookup[uid][iid] = true_r

success_cases, failure_cases = [], []
for uid in power_users[:50]:
    recs = get_top_n(svd, uid, df, all_movie_ids, movies, n=10)
    for _, row in recs.iterrows():
        mid = row['movie_id']
        if mid in test_lookup[uid]:
            actual = test_lookup[uid][mid]
            entry = {
                'user_id': int(uid),
                'title': str(row['title'])[:35],
                'predicted': float(row['predicted_rating']),
                'actual': float(actual),
                'error': round(abs(row['predicted_rating'] - actual), 2)
            }
            if actual >= 4.0:
                success_cases.append(entry)
            elif actual <= 2.0:
                failure_cases.append(entry)

print(f"\n\n{'='*65}")
print("SUCCESS & FAILURE ANALYSIS")
print(f"{'='*65}")
print(f"Successes (recommended movie user actually rated ≥4): {len(success_cases)}")
print(f"Failures  (recommended movie user actually rated ≤2): {len(failure_cases)}")

if success_cases:
    print("\nSample Success Cases:")
    for s in success_cases[:5]:
        print(f"  User {s['user_id']:7d} | pred={s['predicted']:.2f} actual={s['actual']:.0f} | {s['title']}")

if failure_cases:
    print("\nSample Failure Cases:")
    for f in failure_cases[:5]:
        print(f"  User {f['user_id']:7d} | pred={f['predicted']:.2f} actual={f['actual']:.0f} | {f['title']}")

json.dump({'recommendations': all_recs,
           'success_cases': success_cases[:20],
           'failure_cases': failure_cases[:20]},
          open('results/recommendations.json','w'), indent=2, default=str)

# ══ PLOT: Recommendation cards ════════════════════════════
fig = plt.figure(figsize=(16, 15))
fig.patch.set_facecolor('#FAFAFA')
gs  = gridspec.GridSpec(3, 1, hspace=0.7)
colors_list = [PAL[0], PAL[1], PAL[2]]

for row_idx, (label, uid) in enumerate(sample_users.items()):
    recs   = get_top_n(svd, uid, df, all_movie_ids, movies, n=10)
    ax     = fig.add_subplot(gs[row_idx])
    titles = [str(t)[:32] if pd.notna(t) else 'Unknown' for t in recs['title'].tolist()]
    scores = recs['predicted_rating'].tolist()
    bar_colors = ['#c6dbef' if s < 4.0 else colors_list[row_idx] for s in scores]
    bars = ax.barh(range(10), scores[::-1], color=bar_colors[::-1],
                   edgecolor='white', linewidth=0.5, height=0.72)
    for bar, score in zip(bars, scores[::-1]):
        ax.text(bar.get_width()+0.03, bar.get_y()+bar.get_height()/2,
                f'{score:.2f}★', va='center', fontsize=8.5, fontweight='bold',
                color=colors_list[row_idx])
    ax.set_yticks(range(10))
    ax.set_yticklabels(titles[::-1], fontsize=9)
    ax.set_xlim(1, 6.0)
    ax.set_xlabel('Predicted Rating', fontsize=9)
    ax.set_title(f'{label}  (User {uid}, {uc[uid]} ratings in training)',
                 fontweight='bold', color=colors_list[row_idx], fontsize=11)
    ax.axvline(3.5, color='#999', ls='--', lw=1, alpha=0.7)
    ax.text(3.52, 9.5, 'Relevance\nthreshold', fontsize=7, color='#888', va='top')

fig.suptitle('SVD Model — Top-10 Personalized Recommendations\nper User Type',
             fontsize=15, fontweight='bold', color='#221F1F')
plt.savefig('plots/09_recommendation_cards.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
plt.close(); print("\nSaved: plots/09_recommendation_cards.png")

# ══ PLOT: Success vs failure error comparison ═════════════
if success_cases and failure_cases:
    fig, axes = plt.subplots(1, 2, figsize=(12,5))
    fig.patch.set_facecolor('#FAFAFA')
    fig.suptitle('Recommendation Quality Analysis', fontsize=13, fontweight='bold')
    s_errors = [s['error'] for s in success_cases]
    f_errors = [f['error'] for f in failure_cases]
    axes[0].hist(s_errors, bins=20, color=PAL[2], edgecolor='white', alpha=0.85)
    axes[0].set_title(f'Prediction Error — Success Cases\n(user rated ≥4)  n={len(s_errors)}', fontweight='bold')
    axes[0].set_xlabel('|Predicted − Actual|')
    axes[1].hist(f_errors, bins=20, color=PAL[0], edgecolor='white', alpha=0.85)
    axes[1].set_title(f'Prediction Error — Failure Cases\n(user rated ≤2)  n={len(f_errors)}', fontweight='bold')
    axes[1].set_xlabel('|Predicted − Actual|')
    plt.tight_layout()
    plt.savefig('plots/10_success_failure.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
    plt.close(); print("Saved: plots/10_success_failure.png")

print("\nAll recommendation outputs saved to results/")
