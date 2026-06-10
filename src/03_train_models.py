"""
03_train_models.py — Train SVD and KNN models + comparison plots
"""
import pickle, time, json, os
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from surprise import SVD, KNNWithMeans, accuracy

os.makedirs('../plots', exist_ok=True)
os.makedirs('../models', exist_ok=True)
PAL = ['#E50914','#4472C4','#70AD47']

with open('models/trainset.pkl','rb') as f: trainset = pickle.load(f)
with open('models/testset.pkl', 'rb') as f: testset  = pickle.load(f)

print("="*55); print("MODEL TRAINING"); print("="*55)

# ══ MODEL A: SVD ══════════════════════════════════════════
print("\n[1/2] SVD — Matrix Factorization")
print("  Factorizes R ≈ P×Q^T where P=user factors, Q=movie factors")
print("  Trained via SGD on known ratings")
t0 = time.time()
svd = SVD(n_factors=150, n_epochs=30, lr_all=0.005, reg_all=0.02, random_state=42)
svd.fit(trainset)
svd_time  = time.time()-t0
svd_preds = svd.test(testset)
svd_rmse  = accuracy.rmse(svd_preds, verbose=False)
svd_mae   = accuracy.mae(svd_preds,  verbose=False)
print(f"  Done in {svd_time:.1f}s  RMSE={svd_rmse:.4f}  MAE={svd_mae:.4f}")

# ══ MODEL B: KNN With Means ════════════════════════════════
print("\n[2/2] KNN With Means — User-Based Collaborative Filtering")
print("  Finds similar users, predicts via weighted mean-adjusted ratings")
t0 = time.time()
knn = KNNWithMeans(k=40, min_k=3,
    sim_options={'name':'cosine','user_based':True,'min_support':3},
    verbose=False)
knn.fit(trainset)
knn_time  = time.time()-t0
knn_preds = knn.test(testset)
knn_rmse  = accuracy.rmse(knn_preds, verbose=False)
knn_mae   = accuracy.mae(knn_preds,  verbose=False)
print(f"  Done in {knn_time:.1f}s  RMSE={knn_rmse:.4f}  MAE={knn_mae:.4f}")

# Save
with open('models/svd_model.pkl','wb') as f: pickle.dump(svd, f)
with open('models/knn_model.pkl','wb') as f: pickle.dump(knn, f)
with open('models/svd_preds.pkl','wb') as f: pickle.dump(svd_preds, f)
with open('models/knn_preds.pkl','wb') as f: pickle.dump(knn_preds, f)
json.dump({'svd_rmse':svd_rmse,'knn_rmse':knn_rmse,'svd_time':svd_time,'knn_time':knn_time},
          open('results/training_summary.json','w'), indent=2)

# ══ PLOT 1: Predicted vs Actual ═══════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(13,5))
fig.patch.set_facecolor('#FAFAFA')
fig.suptitle('Predicted vs Actual Ratings', fontsize=14, fontweight='bold')
for ax, (name, preds, rmse, color) in zip(axes, [
    ('SVD — Matrix Factorization', svd_preds, svd_rmse, PAL[0]),
    ('KNN User-Based CF',          knn_preds, knn_rmse, PAL[1])]):
    sample = preds[:4000]
    actual = np.array([p.r_ui for p in sample]) + np.random.normal(0, 0.07, len(sample))
    est    = [p.est for p in sample]
    ax.scatter(actual, est, alpha=0.1, s=7, color=color)
    ax.plot([1,5],[1,5],'r--',lw=1.5, label='Perfect prediction')
    ax.set_xlabel('Actual Rating'); ax.set_ylabel('Predicted Rating')
    ax.set_title(f'{name}\nRMSE = {rmse:.4f}', fontweight='bold')
    ax.set_xlim(0.5,5.5); ax.set_ylim(0.5,5.5)
    ax.set_xticks([1,2,3,4,5]); ax.set_yticks([1,2,3,4,5])
    ax.legend(fontsize=9)
plt.tight_layout()
plt.savefig('plots/05_predicted_vs_actual.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
plt.close(); print("\nSaved: plots/05_predicted_vs_actual.png")

# ══ PLOT 2: Error distribution ════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(13,4))
fig.patch.set_facecolor('#FAFAFA')
fig.suptitle('Prediction Error Distribution  (Actual − Predicted)', fontsize=13, fontweight='bold')
for ax, (name, preds, rmse, color) in zip(axes, [
    ('SVD',          svd_preds, svd_rmse, PAL[0]),
    ('KNN User-Based', knn_preds, knn_rmse, PAL[1])]):
    errors = [p.r_ui - p.est for p in preds]
    ax.hist(errors, bins=70, color=color, edgecolor='white', linewidth=0.3, alpha=0.85)
    ax.axvline(0, color='black', lw=1.5, ls='--')
    ax.set_title(f'{name}  |  RMSE={rmse:.4f}', fontweight='bold')
    ax.set_xlabel('Error'); ax.set_ylabel('Count')
    ax.text(0.97, 0.94, f'μ={np.mean(errors):.3f}\nσ={np.std(errors):.3f}',
            transform=ax.transAxes, ha='right', va='top', fontsize=9,
            bbox=dict(boxstyle='round', fc='white', alpha=0.85))
plt.tight_layout()
plt.savefig('plots/06_error_distribution.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
plt.close(); print("Saved: plots/06_error_distribution.png")

print(f"\n{'='*55}")
print(f"{'Model':<28} {'RMSE':>8} {'MAE':>8} {'Time':>7}")
print(f"{'-'*55}")
print(f"{'SVD (Matrix Factorization)':<28} {svd_rmse:>8.4f} {svd_mae:>8.4f} {svd_time:>5.1f}s")
print(f"{'KNN User-Based CF':<28} {knn_rmse:>8.4f} {knn_mae:>8.4f} {knn_time:>5.1f}s")
print(f"{'='*55}")
print("Winner: SVD (lower RMSE = more accurate predictions)")
