"""
04_evaluate.py — Full evaluation: RMSE + MAP@10 (mandatory) + extras
"""
import pickle, json, os
import numpy as np, pandas as pd
import matplotlib.pyplot as plt
from collections import defaultdict

os.makedirs('../results', exist_ok=True)
os.makedirs('../plots', exist_ok=True)
PAL = ['#E50914','#4472C4','#70AD47','#ED7D31']

with open('models/svd_preds.pkl','rb') as f: svd_preds = pickle.load(f)
with open('models/knn_preds.pkl','rb') as f: knn_preds = pickle.load(f)

# ══ METRIC FUNCTIONS ══════════════════════════════════════
def rmse(preds):
    return np.sqrt(np.mean([(p.r_ui-p.est)**2 for p in preds]))

def mae(preds):
    return np.mean([abs(p.r_ui-p.est) for p in preds])

def compute_map_at_k(preds, k=10, threshold=3.5):
    """
    MAP@K = Mean Average Precision at K
    Relevance threshold = 3.5 (as required by problem statement)
    For each user:
      - Sort test predictions by PREDICTED score (= our ranked list)
      - Walk top-K; each relevant hit adds Precision@position
      - AP = sum / min(|relevant|, K)
    MAP = mean AP across users with ≥1 relevant item
    """
    user_p = defaultdict(list)
    for p in preds:
        user_p[p.uid].append(p)
    aps = []
    for uid, up in user_p.items():
        up_sorted  = sorted(up, key=lambda x: x.est, reverse=True)
        top_k      = up_sorted[:k]
        n_relevant = sum(1 for p in up if p.r_ui >= threshold)
        if n_relevant == 0: continue
        hits, ps = 0, 0.0
        for i, p in enumerate(top_k):
            if p.r_ui >= threshold:
                hits += 1; ps += hits/(i+1)
        aps.append(ps / min(n_relevant, k))
    return float(np.mean(aps)) if aps else 0.0

def precision_recall_at_k(preds, k=10, threshold=3.5):
    user_p = defaultdict(list)
    for p in preds: user_p[p.uid].append(p)
    prec, rec = [], []
    for uid, up in user_p.items():
        top_k      = sorted(up, key=lambda x: x.est, reverse=True)[:k]
        n_rel      = sum(1 for p in up      if p.r_ui >= threshold)
        n_hits     = sum(1 for p in top_k   if p.r_ui >= threshold)
        if n_rel > 0:
            prec.append(n_hits/k)
            rec.append(n_hits/n_rel)
    return float(np.mean(prec)), float(np.mean(rec))

# ══ COMPUTE ALL ════════════════════════════════════════════
print("="*62); print("EVALUATION RESULTS  (Real Netflix Prize Data)"); print("="*62)

results = {}
for name, preds in [('SVD', svd_preds), ('KNN_UserBased', knn_preds)]:
    r   = rmse(preds)
    m   = mae(preds)
    map10 = compute_map_at_k(preds, k=10, threshold=3.5)
    p10, r10 = precision_recall_at_k(preds, k=10)
    results[name] = {'RMSE':round(r,4),'MAE':round(m,4),
                     'MAP@10':round(map10,4),'Precision@10':round(p10,4),'Recall@10':round(r10,4)}
    print(f"\n{name}:")
    print(f"  RMSE         : {r:.4f}   ← mandatory")
    print(f"  MAE          : {m:.4f}")
    print(f"  MAP@10       : {map10:.4f}   ← mandatory (threshold=3.5)")
    print(f"  Precision@10 : {p10:.4f}")
    print(f"  Recall@10    : {r10:.4f}")

with open('results/metrics.json','w') as f: json.dump(results, f, indent=2)
print("\nSaved: results/metrics.json")

# ══ PLOT 1: Model comparison bar chart ═════════════════════
metrics = ['RMSE','MAE','MAP@10','Precision@10','Recall@10']
x = np.arange(len(metrics))
w = 0.35
fig, axes = plt.subplots(1, 2, figsize=(15,5))
fig.patch.set_facecolor('#FAFAFA')
fig.suptitle('Model Comparison — SVD vs KNN User-Based Collaborative Filtering',
             fontsize=14, fontweight='bold')

# All metrics
ax = axes[0]
for i, (nm, color) in enumerate(zip(results.keys(), [PAL[0], PAL[1]])):
    vals = [results[nm][m] for m in metrics]
    bars = ax.bar(x+i*w-w/2, vals, w, label=nm.replace('_',' '), color=color,
                  edgecolor='white', linewidth=0.7, alpha=0.9)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.005,
                f'{val:.3f}', ha='center', va='bottom', fontsize=8, fontweight='bold')
ax.set_xticks(x); ax.set_xticklabels(metrics, fontsize=10)
ax.set_ylabel('Score'); ax.set_title('All Metrics', fontweight='bold')
ax.legend(fontsize=10); ax.set_ylim(0, max(results['SVD']['RMSE'],results['KNN_UserBased']['RMSE'])*1.3)
ax.axhline(0, color='black', lw=0.5)

# Mandatory metrics highlighted
ax2 = axes[1]
mand = ['RMSE','MAP@10']
x2 = np.arange(2)
for i, (nm, color) in enumerate(zip(results.keys(), [PAL[0], PAL[1]])):
    vals = [results[nm][m] for m in mand]
    bars = ax2.bar(x2+i*w-w/2, vals, w, label=nm.replace('_',' '), color=color,
                   edgecolor='white', linewidth=0.7)
    for bar, val in zip(bars, vals):
        ax2.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.005,
                 f'{val:.4f}', ha='center', va='bottom', fontsize=11, fontweight='bold')
ax2.set_xticks(x2)
ax2.set_xticklabels(['RMSE\n(lower is better)','MAP@10\n(higher is better)'], fontsize=11)
ax2.set_ylabel('Score'); ax2.set_title('Mandatory Metrics', fontweight='bold', fontsize=12)
ax2.legend(fontsize=10)
plt.tight_layout()
plt.savefig('plots/07_model_comparison.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
plt.close(); print("Saved: plots/07_model_comparison.png")

# ══ PLOT 2: MAP@K curve ═══════════════════════════════════
fig, ax = plt.subplots(figsize=(9,5))
fig.patch.set_facecolor('#FAFAFA')
k_vals = list(range(1,16))
for nm, preds, color in [('SVD',svd_preds,PAL[0]),('KNN User-Based',knn_preds,PAL[1])]:
    curve = [compute_map_at_k(preds, k=k) for k in k_vals]
    ax.plot(k_vals, curve, marker='o', ms=5, lw=2.5, color=color, label=nm)
ax.axvline(10, color='black', ls='--', lw=1.2, alpha=0.6, label='K=10 (mandatory)')
ax.set_xlabel('K'); ax.set_ylabel('MAP@K')
ax.set_title('MAP@K Curve  (relevance threshold = 3.5)', fontweight='bold', fontsize=12)
ax.legend(fontsize=10); ax.set_xticks(k_vals)
plt.tight_layout()
plt.savefig('plots/08_map_k_curve.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
plt.close(); print("Saved: plots/08_map_k_curve.png")

# ══ Summary table ══════════════════════════════════════════
df_r = pd.DataFrame(results).T
print("\n" + "="*62)
print("FINAL METRICS TABLE")
print("="*62)
print(df_r.to_string())
df_r.to_csv('results/metrics_table.csv')
print("\nSaved: results/metrics_table.csv")
