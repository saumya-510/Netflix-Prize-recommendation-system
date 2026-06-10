"""
01_eda.py — Exploratory Data Analysis on real Netflix Prize data
Generates 4 publication-quality plots saved to plots/
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns
import os, json, warnings
warnings.filterwarnings('ignore')

os.makedirs('../plots', exist_ok=True)
os.makedirs('../results', exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False})
PAL = ['#E50914','#221F1F','#564d4d','#B81D24','#F5F5F1','#831010']

# ── Load ───────────────────────────────────────────────────
df     = pd.read_csv('data/netflix_sample.csv')
movies = pd.read_csv('data/movies.csv', encoding='latin-1', header=None,
                     names=['movie_id','year','title'], on_bad_lines='skip')
df['date'] = pd.to_datetime(df['date'])

n_users   = df['user_id'].nunique()
n_movies  = df['movie_id'].nunique()
n_ratings = len(df)
sparsity  = 1 - n_ratings / (n_users * n_movies)

print("="*55)
print("DATASET OVERVIEW (Real Netflix Prize Data)")
print("="*55)
print(f"Total ratings    : {n_ratings:,}")
print(f"Unique users     : {n_users:,}")
print(f"Unique movies    : {n_movies:,}")
print(f"Matrix sparsity  : {sparsity:.4%}")
print(f"Mean rating      : {df['rating'].mean():.3f}")
print(f"Std  rating      : {df['rating'].std():.3f}")
print(f"Date range       : {df['date'].min().date()} → {df['date'].max().date()}")

rpu = df.groupby('user_id')['rating'].count()
rpm = df.groupby('movie_id')['rating'].count()

# ═══════════════════════════════════════════════════════════
# PLOT 1 — Six-panel EDA overview
# ═══════════════════════════════════════════════════════════
fig = plt.figure(figsize=(18, 12))
fig.patch.set_facecolor('#FAFAFA')
gs  = gridspec.GridSpec(2, 3, figure=fig, hspace=0.42, wspace=0.35)

# 1a. Rating distribution
ax1 = fig.add_subplot(gs[0, 0])
rc  = df['rating'].value_counts().sort_index()
bars = ax1.bar(rc.index, rc.values, color=PAL[0], edgecolor='white', linewidth=0.8, width=0.65)
for bar, val in zip(bars, rc.values):
    ax1.text(bar.get_x()+bar.get_width()/2, bar.get_height()+4000,
             f'{val/n_ratings*100:.1f}%', ha='center', fontsize=9, fontweight='bold', color='#333')
ax1.set_title('Rating Distribution', fontweight='bold', fontsize=12)
ax1.set_xlabel('Star Rating'); ax1.set_ylabel('Number of Ratings')
ax1.set_xticks([1,2,3,4,5])

# 1b. Ratings per user (log)
ax2 = fig.add_subplot(gs[0, 1])
ax2.hist(rpu, bins=60, color='#4472C4', edgecolor='white', linewidth=0.4, alpha=0.88)
ax2.axvline(rpu.median(), color=PAL[0], lw=2, ls='--', label=f'Median = {rpu.median():.0f}')
ax2.axvline(rpu.mean(),   color='#228B22', lw=2, ls=':', label=f'Mean = {rpu.mean():.1f}')
ax2.set_yscale('log')
ax2.set_title('Ratings per User  (log scale)', fontweight='bold', fontsize=12)
ax2.set_xlabel('Number of Ratings'); ax2.set_ylabel('Users (log)')
ax2.legend(fontsize=9)

# 1c. Ratings per movie
ax3 = fig.add_subplot(gs[0, 2])
ax3.hist(rpm, bins=60, color='#ED7D31', edgecolor='white', linewidth=0.4, alpha=0.88)
ax3.axvline(rpm.median(), color=PAL[0], lw=2, ls='--', label=f'Median = {rpm.median():.0f}')
ax3.set_yscale('log')
ax3.set_title('Ratings per Movie  (log scale)', fontweight='bold', fontsize=12)
ax3.set_xlabel('Number of Ratings'); ax3.set_ylabel('Movies (log)')
ax3.legend(fontsize=9)

# 1d. Top 15 most-rated movies
ax4 = fig.add_subplot(gs[1, 0])
top_m = rpm.nlargest(15).reset_index()
top_m.columns = ['movie_id','count']
top_m = top_m.merge(movies[['movie_id','title']], on='movie_id', how='left')
top_m['short'] = top_m['title'].str[:28].fillna(top_m['movie_id'].astype(str))
colors_bar = [PAL[0] if i < 3 else '#4472C4' for i in range(len(top_m))]
ax4.barh(range(len(top_m)), top_m['count'].values[::-1], color=colors_bar, edgecolor='white')
ax4.set_yticks(range(len(top_m)))
ax4.set_yticklabels(top_m['short'].tolist()[::-1], fontsize=8)
ax4.set_title('Top 15 Most-Rated Movies', fontweight='bold', fontsize=12)
ax4.set_xlabel('Number of Ratings')

# 1e. Average rating distribution
ax5 = fig.add_subplot(gs[1, 1])
movie_stats = df.groupby('movie_id').agg(avg=('rating','mean'), cnt=('rating','count')).reset_index()
well_rated  = movie_stats[movie_stats['cnt'] >= 100]
ax5.hist(well_rated['avg'], bins=40, color='#70AD47', edgecolor='white', linewidth=0.4)
ax5.axvline(well_rated['avg'].mean(), color=PAL[0], lw=2, ls='--',
            label=f"Mean = {well_rated['avg'].mean():.2f}")
ax5.set_title('Avg Rating per Movie\n(≥100 ratings)', fontweight='bold', fontsize=12)
ax5.set_xlabel('Average Star Rating'); ax5.set_ylabel('Number of Movies')
ax5.legend(fontsize=9)

# 1f. Rating volume over time
ax6 = fig.add_subplot(gs[1, 2])
df['ym'] = df['date'].dt.to_period('Q')
qtr = df.groupby('ym').size().reset_index(name='count')
qtr['dt'] = qtr['ym'].dt.to_timestamp()
ax6.fill_between(qtr['dt'], qtr['count'], alpha=0.35, color='#7030A0')
ax6.plot(qtr['dt'], qtr['count'], color='#7030A0', lw=2)
ax6.set_title('Rating Volume Over Time\n(quarterly)', fontweight='bold', fontsize=12)
ax6.set_xlabel('Date'); ax6.set_ylabel('Ratings per Quarter')
ax6.tick_params(axis='x', rotation=30)

fig.suptitle('Netflix Prize Dataset — Exploratory Data Analysis',
             fontsize=16, fontweight='bold', y=1.01, color='#221F1F')
plt.savefig('plots/01_eda_overview.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
plt.close()
print("Saved: plots/01_eda_overview.png")

# ═══════════════════════════════════════════════════════════
# PLOT 2 — User segmentation & Lorenz curve
# ═══════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
fig.patch.set_facecolor('#FAFAFA')

user_act = rpu.reset_index(); user_act.columns = ['user_id','n_ratings']
user_act['segment'] = pd.cut(user_act['n_ratings'],
    bins=[0,5,20,100,np.inf],
    labels=['Casual (1-5)','Light (6-20)','Moderate (21-100)','Power (>100)'])
seg_c = user_act['segment'].value_counts()
colors_pie = [PAL[0],'#4472C4','#ED7D31','#70AD47']
wedges,texts,auto = axes[0].pie(seg_c.values, labels=seg_c.index,
    autopct='%1.1f%%', colors=colors_pie, startangle=140,
    wedgeprops={'edgecolor':'white','linewidth':1.5}, textprops={'fontsize':9})
for a in auto: a.set_fontsize(9); a.set_fontweight('bold')
axes[0].set_title('User Segments by Activity', fontweight='bold', fontsize=12)

rpu_sorted  = np.sort(rpu.values)
cum_users   = np.arange(1, len(rpu_sorted)+1) / len(rpu_sorted) * 100
cum_ratings = np.cumsum(rpu_sorted) / rpu_sorted.sum() * 100
axes[1].plot(cum_users, cum_ratings, color=PAL[0], lw=2.5, label='Netflix data')
axes[1].plot([0,100],[0,100], 'k--', lw=1, alpha=0.5, label='Perfect equality')
idx10 = int(len(cum_users)*0.9)
pct = 100 - cum_ratings[idx10]
axes[1].annotate(f'Top 10% users\n→ {pct:.0f}% of ratings',
    xy=(cum_users[idx10], cum_ratings[idx10]),
    xytext=(45, 20), fontsize=9,
    arrowprops=dict(arrowstyle='->', color=PAL[0]),
    bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))
axes[1].set_xlabel('Cumulative % of Users (least → most active)')
axes[1].set_ylabel('Cumulative % of Ratings')
axes[1].set_title('Rating Inequality (Lorenz Curve)', fontweight='bold', fontsize=12)
axes[1].legend(fontsize=9)
axes[1].set_xlim(0,100); axes[1].set_ylim(0,100)
plt.tight_layout()
plt.savefig('plots/02_user_analysis.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
plt.close()
print("Saved: plots/02_user_analysis.png")

# ═══════════════════════════════════════════════════════════
# PLOT 3 — Sparsity heatmap
# ═══════════════════════════════════════════════════════════
fig, ax = plt.subplots(figsize=(11, 7))
fig.patch.set_facecolor('#FAFAFA')
top_u  = rpu.nlargest(50).index
top_mv = rpm.nlargest(50).index
sub    = df[df['user_id'].isin(top_u) & df['movie_id'].isin(top_mv)]
mat    = sub.pivot_table(index='user_id', columns='movie_id', values='rating')
ax.set_facecolor('#e8e8e8')
sns.heatmap(mat, cmap='YlOrRd', vmin=1, vmax=5,
            linewidths=0.15, linecolor='#eeeeee', ax=ax,
            cbar_kws={'label':'Rating','shrink':0.8},
            mask=mat.isna())
ax.set_title(f'User–Movie Rating Matrix  (Top 50 users × Top 50 movies)\n'
             f'Grey = unrated  |  Overall sample sparsity = {sparsity:.1%}',
             fontweight='bold', fontsize=12)
ax.set_xlabel('Movie ID'); ax.set_ylabel('User ID')
ax.tick_params(labelsize=6)
plt.tight_layout()
plt.savefig('plots/03_sparsity_heatmap.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
plt.close()
print("Saved: plots/03_sparsity_heatmap.png")

# ═══════════════════════════════════════════════════════════
# PLOT 4 — Top & bottom rated movies
# ═══════════════════════════════════════════════════════════
fig, axes = plt.subplots(1, 2, figsize=(15, 6))
fig.patch.set_facecolor('#FAFAFA')
well = movie_stats[movie_stats['cnt'] >= 200].merge(movies[['movie_id','title']], on='movie_id', how='left')
well['short'] = well['title'].str[:32].fillna('Unknown')
top15 = well.nlargest(15, 'avg')
bot15 = well.nsmallest(15, 'avg')

axes[0].barh(range(len(top15)), top15['avg'].values, color=PAL[0], edgecolor='white')
axes[0].set_yticks(range(len(top15)))
axes[0].set_yticklabels(top15['short'].values, fontsize=8)
axes[0].set_xlim(3.5, 5.2)
axes[0].set_title('Top 15 Highest-Rated Movies\n(≥200 ratings)', fontweight='bold', fontsize=12)
axes[0].set_xlabel('Average Rating')
for i, (avg, cnt) in enumerate(zip(top15['avg'], top15['cnt'])):
    axes[0].text(avg+0.02, i, f'{avg:.2f}  n={cnt:,}', va='center', fontsize=7.5)
axes[0].invert_yaxis()

axes[1].barh(range(len(bot15)), bot15['avg'].values, color='#4472C4', edgecolor='white')
axes[1].set_yticks(range(len(bot15)))
axes[1].set_yticklabels(bot15['short'].values, fontsize=8)
axes[1].set_title('Bottom 15 Lowest-Rated Movies\n(≥200 ratings)', fontweight='bold', fontsize=12)
axes[1].set_xlabel('Average Rating')
for i, (avg, cnt) in enumerate(zip(bot15['avg'], bot15['cnt'])):
    axes[1].text(bot15['avg'].min()+0.05, i, f'{avg:.2f}  n={cnt:,}', va='center', fontsize=7.5)
axes[1].invert_yaxis()

plt.tight_layout()
plt.savefig('plots/04_top_bottom_movies.png', dpi=150, bbox_inches='tight', facecolor='#FAFAFA')
plt.close()
print("Saved: plots/04_top_bottom_movies.png")

# Save stats for report
stats = {
    'n_ratings': n_ratings, 'n_users': n_users, 'n_movies_sample': n_movies,
    'sparsity_pct': round(sparsity*100, 4),
    'mean_rating': round(float(df['rating'].mean()),3),
    'median_ratings_per_user': float(rpu.median()),
    'mean_ratings_per_user':   round(float(rpu.mean()),1),
    'top10pct_users_hold_pct_ratings': round(float(pct),1),
}
with open('results/eda_stats.json','w') as f: json.dump(stats, f, indent=2)
print("Saved: results/eda_stats.json")
print("\nEDA COMPLETE — 4 plots in plots/")
