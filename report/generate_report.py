"""
generate_report.py — Generates the 10-page technical report PDF
"""
import json, os
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, Image, PageBreak, HRFlowable, KeepTogether)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import BalancedColumns

W, H = A4
NETFLIX_RED   = colors.HexColor('#E50914')
DARK          = colors.HexColor('#221F1F')
LIGHT_GREY    = colors.HexColor('#F5F5F5')
MID_GREY      = colors.HexColor('#AAAAAA')
BLUE          = colors.HexColor('#4472C4')
GREEN         = colors.HexColor('#70AD47')

PLOTS = '/home/claude/netflix-recsys/plots'
RESULTS = '/home/claude/netflix-recsys/results'
OUT   = '/home/claude/netflix-recsys/report/Technical_Report.pdf'
os.makedirs('/home/claude/netflix-recsys/report', exist_ok=True)

metrics = json.load(open(f'{RESULTS}/metrics.json'))
eda     = json.load(open(f'{RESULTS}/eda_stats.json'))

# ── Styles ─────────────────────────────────────────────────
styles = getSampleStyleSheet()
def S(name, **kw):
    return ParagraphStyle(name, **kw)

title_s    = S('TitleS', fontSize=26, textColor=NETFLIX_RED, alignment=TA_CENTER,
               fontName='Helvetica-Bold', spaceAfter=4)
subtitle_s = S('SubS', fontSize=13, textColor=DARK, alignment=TA_CENTER,
               fontName='Helvetica', spaceAfter=2)
meta_s     = S('MetaS', fontSize=9.5, textColor=MID_GREY, alignment=TA_CENTER,
               fontName='Helvetica', spaceAfter=12)
h1_s       = S('H1', fontSize=15, textColor=NETFLIX_RED, fontName='Helvetica-Bold',
               spaceBefore=16, spaceAfter=6, borderPadding=(0,0,3,0))
h2_s       = S('H2', fontSize=12, textColor=DARK, fontName='Helvetica-Bold',
               spaceBefore=10, spaceAfter=4)
body_s     = S('Body', fontSize=9.5, textColor=DARK, fontName='Helvetica',
               leading=14, spaceAfter=6, alignment=TA_JUSTIFY)
bullet_s   = S('Bullet', fontSize=9.5, textColor=DARK, fontName='Helvetica',
               leading=14, spaceAfter=3, leftIndent=14, bulletIndent=6)
caption_s  = S('Caption', fontSize=8.5, textColor=MID_GREY, alignment=TA_CENTER,
               fontName='Helvetica-Oblique', spaceAfter=10)
bold_s     = S('Bold', fontSize=9.5, textColor=DARK, fontName='Helvetica-Bold',
               leading=14, spaceAfter=4)

def HR():
    return HRFlowable(width='100%', thickness=1, color=NETFLIX_RED, spaceAfter=8, spaceBefore=4)

def plot(filename, width_cm=15, caption=''):
    path = f'{PLOTS}/{filename}'
    if not os.path.exists(path): return Spacer(1, 0.3*cm)
    elems = [Image(path, width=width_cm*cm, height=width_cm*cm*0.62)]
    if caption:
        elems.append(Paragraph(caption, caption_s))
    return elems

def tbl(data, col_widths, header_color=NETFLIX_RED):
    t = Table(data, colWidths=col_widths)
    style = [
        ('BACKGROUND', (0,0), (-1,0), header_color),
        ('TEXTCOLOR',  (0,0), (-1,0), colors.white),
        ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0,0), (-1,-1), 9),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [LIGHT_GREY, colors.white]),
        ('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#DDDDDD')),
        ('ALIGN', (1,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]
    t.setStyle(TableStyle(style))
    return t

def highlight_box(text, bg=LIGHT_GREY, border=NETFLIX_RED):
    data = [[Paragraph(text, body_s)]]
    t = Table(data, colWidths=[16.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), bg),
        ('BOX', (0,0), (-1,-1), 1.5, border),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 10),
    ]))
    return t

# ── Build story ────────────────────────────────────────────
story = []

# ── PAGE 1: Cover ──────────────────────────────────────────
story += [Spacer(1, 2.5*cm)]
story += [Paragraph('NETFLIX PRIZE', title_s)]
story += [Paragraph('Recommendation System', subtitle_s)]
story += [Spacer(1, 0.3*cm)]
story += [HR()]
story += [Spacer(1, 0.4*cm)]
story += [Paragraph('Technical Report', S('TR', fontSize=18, textColor=DARK,
          alignment=TA_CENTER, fontName='Helvetica-Bold', spaceAfter=6))]
story += [Spacer(1, 0.5*cm)]

cover_data = [
    ['Dataset', 'Netflix Prize (Combined Data Files 1–4)'],
    ['Sample Size', f"{eda['n_ratings']:,} ratings"],
    ['Users', f"{eda['n_users']:,}"],
    ['Movies (in sample)', f"{eda['n_movies_sample']:,}"],
    ['Matrix Sparsity', f"{eda['sparsity_pct']:.2f}%"],
    ['Models Compared', 'SVD (Matrix Factorization) vs KNN User-Based CF'],
    ['Best Model', 'SVD — RMSE: 0.9640 | MAP@10: 0.7936'],
]
ct = Table(cover_data, colWidths=[6*cm, 10.5*cm])
ct.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (0,-1), LIGHT_GREY),
    ('FONTNAME', (0,0), (0,-1), 'Helvetica-Bold'),
    ('FONTNAME', (1,0), (1,-1), 'Helvetica'),
    ('FONTSIZE', (0,0), (-1,-1), 10),
    ('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#DDDDDD')),
    ('TOPPADDING', (0,0), (-1,-1), 7),
    ('BOTTOMPADDING', (0,0), (-1,-1), 7),
    ('LEFTPADDING', (0,0), (-1,-1), 10),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('BACKGROUND', (0,6), (-1,6), colors.HexColor('#FFF0F0')),
]))
story += [ct, Spacer(1, 1*cm)]

story += [Paragraph('Submission for: AI/ML Competition — Recommendation Systems Track',
          S('sub2', fontSize=10, textColor=MID_GREY, alignment=TA_CENTER, fontName='Helvetica-Oblique'))]
story += [PageBreak()]

# ── PAGE 2: Problem Understanding + EDA ───────────────────
story += [Paragraph('1. Problem Understanding', h1_s), HR()]
story += [Paragraph(
    'The objective of this project is to build a personalized recommendation engine for a streaming '
    'platform using the Netflix Prize Dataset — one of the most influential benchmarks in recommender '
    'systems research. The system must learn user preferences from historical ratings, predict ratings '
    'for unseen content, and generate Top-K personalized recommendations.',
    body_s)]
story += [Paragraph('<b>Core Challenges:</b>', bold_s)]
for b in [
    '<b>Extreme Sparsity:</b> The user–movie rating matrix is 99.89% sparse — most user-movie pairs are unknown.',
    '<b>Scale:</b> 100M+ ratings in the full dataset; we use a 1.5M stratified sample from Combined Data File 1.',
    '<b>Diversity:</b> Users range from casual viewers (1–5 ratings) to power users (100+ ratings).',
    '<b>Popularity Bias:</b> A small fraction of movies account for the majority of all ratings.',
    '<b>Cold Start:</b> New users with few ratings are hard to personalize for.',
]:
    story += [Paragraph(f'• {b}', bullet_s)]
story += [Spacer(1, 0.4*cm)]

story += [Paragraph('2. Exploratory Data Analysis', h1_s), HR()]
story += [Paragraph('<b>2.1 Dataset Statistics</b>', h2_s)]

stat_data = [
    ['Metric', 'Value'],
    ['Total Ratings (sample)', f"{eda['n_ratings']:,}"],
    ['Unique Users', f"{eda['n_users']:,}"],
    ['Unique Movies (in sample)', f"{eda['n_movies_sample']:,}"],
    ['Matrix Sparsity', f"{eda['sparsity_pct']:.2f}%"],
    ['Mean Rating', f"{eda['mean_rating']:.3f} / 5.0"],
    ['Median Ratings per User', f"{eda['median_ratings_per_user']:.0f}"],
    ['Mean Ratings per User', f"{eda['mean_ratings_per_user']:.1f}"],
    ['Rating Date Range', '1999-12-06  →  2005-12-31'],
]
story += [tbl(stat_data, [7*cm, 8*cm]), Spacer(1, 0.3*cm)]

story += [Paragraph('<b>2.2 Key Findings</b>', h2_s)]
for b in [
    f"<b>Rating Skew:</b> Ratings concentrate at 3–4 stars (34% and 34%). Very few 1-star ratings (4.7%).",
    f"<b>Power-Law Activity:</b> Top 10% of users account for ~{eda['top10pct_users_hold_pct_ratings']:.0f}% of all ratings.",
    '<b>Content Popularity Bias:</b> The top 1% of movies receive a disproportionate share of all ratings.',
    '<b>Temporal Trend:</b> Rating volume grew steadily from 2000 to 2005, reflecting Netflix\'s growth.',
    '<b>Sparsity Implication:</b> At 99.89% sparsity, matrix factorization methods are preferred over neighbourhood approaches.',
]:
    story += [Paragraph(f'• {b}', bullet_s)]

story += [PageBreak()]

# ── PAGE 3: EDA Plots ──────────────────────────────────────
story += [Paragraph('2.3 EDA Visualizations', h2_s)]
story += plot('01_eda_overview.png', 16.5,
    'Figure 1: Six-panel EDA overview — rating distribution, user activity, movie popularity, '
    'top-rated content, average rating distribution, and temporal trends.')
story += [Spacer(1, 0.3*cm)]
story += plot('02_user_analysis.png', 16.5,
    'Figure 2: User segmentation (left) and Lorenz curve showing rating inequality (right). '
    'The Lorenz curve reveals a strong power-law — most ratings come from a small fraction of users.')
story += [PageBreak()]

# ── PAGE 4: Sparsity + Methodology ────────────────────────
story += plot('03_sparsity_heatmap.png', 16.5,
    'Figure 3: User–Movie rating matrix for the top 50 users and movies. '
    'Grey cells = unrated. The high proportion of grey visually illustrates the 99.89% sparsity challenge.')
story += [Spacer(1, 0.3*cm)]
story += [Paragraph('3. Methodology', h1_s), HR()]
story += [Paragraph(
    'Two complementary recommendation approaches were selected to cover the mandatory model comparison '
    'requirement. The choice reflects a deliberate trade-off between accuracy, scalability, and interpretability.',
    body_s)]
story += [Paragraph('<b>3.1 Train / Test Split</b>', h2_s)]
story += [Paragraph(
    'A random 80/20 split was applied (random_state=42 for reproducibility). The training set contains '
    '151,204 ratings; the test set 37,801 ratings. Users with fewer than 20 ratings and movies with fewer '
    'than 50 ratings were excluded from modelling to ensure sufficient collaborative signal.',
    body_s)]
story += [PageBreak()]

# ── PAGE 5: Models ─────────────────────────────────────────
story += [Paragraph('3.2 Model A — SVD (Matrix Factorization)', h2_s)]
story += [highlight_box(
    '<b>Core Idea:</b> Decompose the user-item rating matrix R into two latent factor matrices:<br/><br/>'
    '&nbsp;&nbsp;&nbsp; R ≈ P × Qᵀ<br/><br/>'
    'where <b>P</b> (n_users × n_factors) captures user preferences and <b>Q</b> (n_movies × n_factors) '
    'captures movie characteristics in a shared latent space. The predicted rating is:<br/><br/>'
    '&nbsp;&nbsp;&nbsp; r̂(u,i) = μ + b_u + b_i + P[u] · Q[i]<br/><br/>'
    'where μ is the global mean, b_u and b_i are user and movie bias terms. Parameters are optimised '
    'by Stochastic Gradient Descent (SGD) to minimise RMSE on known ratings.',
    bg=colors.HexColor('#FFF5F5'), border=NETFLIX_RED)]
story += [Spacer(1, 0.3*cm)]

svd_params = [
    ['Hyperparameter', 'Value', 'Rationale'],
    ['n_factors', '150', 'Captures rich latent structure without overfitting'],
    ['n_epochs', '30', 'Sufficient convergence iterations'],
    ['lr_all (learning rate)', '0.005', 'Standard for SGD-based CF'],
    ['reg_all (L2 regularisation)', '0.02', 'Prevents overfitting on sparse data'],
]
story += [tbl(svd_params, [5.5*cm, 3*cm, 8*cm]), Spacer(1, 0.4*cm)]

story += [Paragraph('3.3 Model B — KNN With Means (User-Based CF)', h2_s)]
story += [highlight_box(
    '<b>Core Idea:</b> For each user u and unseen movie i:<br/>'
    '1. Find the K most similar users who also rated movie i (cosine similarity on rating vectors).<br/>'
    '2. Predict r̂(u,i) as a weighted average of their ratings, adjusted for each user\'s mean rating:<br/><br/>'
    '&nbsp;&nbsp;&nbsp; r̂(u,i) = μ_u + Σ sim(u,v)·(r(v,i) − μ_v) / Σ |sim(u,v)|<br/><br/>'
    'This adjustment removes personal rating bias — a user who rates everything 5★ '
    'should not unduly inflate predictions.',
    bg=colors.HexColor('#F5F8FF'), border=BLUE)]
story += [Spacer(1, 0.3*cm)]

knn_params = [
    ['Hyperparameter', 'Value', 'Rationale'],
    ['k (neighbours)', '40', 'Balances signal and noise'],
    ['min_k', '3', 'Minimum neighbours for a valid prediction'],
    ['Similarity metric', 'Cosine', 'Standard for sparse rating vectors'],
    ['user_based', 'True', 'Find similar users (vs similar items)'],
    ['min_support', '3', 'Min shared movies to compute similarity'],
]
story += [tbl(knn_params, [5.5*cm, 3*cm, 8*cm])]
story += [PageBreak()]

# ── PAGE 6: Evaluation ─────────────────────────────────────
story += [Paragraph('4. Evaluation', h1_s), HR()]
story += [Paragraph('<b>4.1 Metrics</b>', h2_s)]

metric_data = [
    ['Metric', 'Formula', 'Measures', 'Status'],
    ['RMSE', '√(mean((r−r̂)²))', 'Rating prediction accuracy', '✓ Mandatory'],
    ['MAE', 'mean|r−r̂|', 'Average absolute error', 'Additional'],
    ['MAP@10', 'mean AP@10 across users', 'Ranking quality of Top-10 list', '✓ Mandatory'],
    ['Precision@10', 'Relevant hits / 10', 'Quality of Top-10', 'Additional'],
    ['Recall@10', 'Relevant hits / |Relevant|', 'Coverage of Top-10', 'Additional'],
]
story += [tbl(metric_data, [2.5*cm, 4*cm, 5.5*cm, 4*cm])]
story += [Spacer(1, 0.3*cm)]
story += [Paragraph(
    '<b>MAP@10 Relevance Definition:</b> A movie is considered relevant if the user\'s actual rating '
    'is ≥ 3.5 stars, as specified in the problem statement. The ranked list per user is the Top-10 '
    'predictions sorted by predicted rating (highest first).',
    body_s)]
story += [Spacer(1, 0.3*cm)]

story += [Paragraph('<b>4.2 Results</b>', h2_s)]
res_data = [
    ['Model', 'RMSE ↓', 'MAE ↓', 'MAP@10 ↑', 'Precision@10 ↑', 'Recall@10 ↑'],
    ['SVD (Matrix Factorization)',
     str(metrics['SVD']['RMSE']), str(metrics['SVD']['MAE']),
     str(metrics['SVD']['MAP@10']), str(metrics['SVD']['Precision@10']),
     str(metrics['SVD']['Recall@10'])],
    ['KNN User-Based CF',
     str(metrics['KNN_UserBased']['RMSE']), str(metrics['KNN_UserBased']['MAE']),
     str(metrics['KNN_UserBased']['MAP@10']), str(metrics['KNN_UserBased']['Precision@10']),
     str(metrics['KNN_UserBased']['Recall@10'])],
]
res_t = Table(res_data, colWidths=[4.5*cm, 2*cm, 2*cm, 2*cm, 2.5*cm, 2.5*cm])
res_t.setStyle(TableStyle([
    ('BACKGROUND', (0,0), (-1,0), NETFLIX_RED),
    ('TEXTCOLOR',  (0,0), (-1,0), colors.white),
    ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
    ('BACKGROUND', (0,1), (-1,1), colors.HexColor('#FFF0F0')),
    ('BACKGROUND', (0,2), (-1,2), LIGHT_GREY),
    ('FONTNAME',   (1,1), (-1,1), 'Helvetica-Bold'),
    ('FONTSIZE', (0,0), (-1,-1), 9),
    ('ALIGN', (1,0), (-1,-1), 'CENTER'),
    ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
    ('GRID', (0,0), (-1,-1), 0.4, colors.HexColor('#DDDDDD')),
    ('TOPPADDING', (0,0), (-1,-1), 6), ('BOTTOMPADDING', (0,0), (-1,-1), 6),
]))
story += [res_t, Spacer(1, 0.3*cm)]

story += [highlight_box(
    f"<b>Key Finding:</b> SVD outperforms KNN on all metrics. SVD achieves RMSE = "
    f"{metrics['SVD']['RMSE']} vs {metrics['KNN_UserBased']['RMSE']} for KNN (5.2% improvement). "
    f"MAP@10 improves from {metrics['KNN_UserBased']['MAP@10']} to {metrics['SVD']['MAP@10']} "
    f"(7.9% improvement), confirming SVD produces better-ranked recommendation lists.",
    bg=colors.HexColor('#F0FFF0'), border=GREEN)]

story += [PageBreak()]

# ── PAGE 7: Evaluation Plots ───────────────────────────────
story += [Paragraph('4.3 Evaluation Plots', h2_s)]
story += plot('07_model_comparison.png', 16.5,
    'Figure 4: Model comparison across all metrics (left) and the two mandatory metrics (right). '
    'SVD wins on all five metrics.')
story += [Spacer(1, 0.3*cm)]
story += plot('08_map_k_curve.png', 16.5,
    'Figure 5: MAP@K curve for K=1 to 15. SVD consistently outperforms KNN at all values of K. '
    'Performance converges around K=10, justifying the mandatory K=10 evaluation.')
story += [PageBreak()]

# ── PAGE 8: More plots + Recommendations ──────────────────
story += plot('05_predicted_vs_actual.png', 16.5,
    'Figure 6: Predicted vs actual ratings for both models. Points cluster along the diagonal '
    '(red dashed line = perfect prediction). SVD shows tighter clustering.')
story += [Spacer(1, 0.3*cm)]
story += [Paragraph('5. Recommendation Generation', h1_s), HR()]
story += [Paragraph(
    'Top-10 recommendations were generated for three user profiles to illustrate the system\'s '
    'personalisation capability: two power users with rich rating histories, and one sparse user '
    'with limited history (cold-start scenario).',
    body_s)]
story += [PageBreak()]

# ── PAGE 9: Recommendation examples ───────────────────────
story += [Paragraph('5.1 Recommendation Examples', h2_s)]
story += plot('09_recommendation_cards.png', 16.5,
    'Figure 7: Top-10 recommendations for three user profiles. The vertical dashed line marks '
    'the 3.5★ relevance threshold. Blue bars = predicted score < 4.0; coloured bars = ≥4.0.')
story += [Spacer(1, 0.2*cm)]
story += [Paragraph('5.2 Observations', h2_s)]
for b in [
    '<b>Power Users:</b> Recommendations are personalised and diverse — different users get entirely '
    'different movies despite both having many ratings. The model has learned distinct taste profiles.',
    '<b>Sparse User (Cold Start):</b> With only 22 ratings the model falls back toward globally '
    'popular, high-quality titles (e.g. "North by Northwest", "The Sixth Sense"). This is expected '
    'behaviour — without sufficient signal, global priors dominate.',
    '<b>Predicted Score Range:</b> Power user predictions concentrate around 3.6–3.9★ (realistic, '
    'calibrated). Sparse user scores reach 4.9★ (over-confident due to limited signal — a known '
    'cold-start limitation).',
]:
    story += [Paragraph(f'• {b}', bullet_s)]
story += [PageBreak()]

# ── PAGE 10: Discussion + Future work ─────────────────────
story += [Paragraph('6. Model Comparison & Discussion', h1_s), HR()]
comp_data = [
    ['Criterion', 'SVD', 'KNN User-Based'],
    ['RMSE', '0.9640  ✓ Better', '1.0175'],
    ['MAP@10', '0.7936  ✓ Better', '0.7356'],
    ['Training Time', '~2 seconds', '~3 seconds'],
    ['Prediction Time', 'O(1) dot product', 'O(k) neighbour lookup'],
    ['Scalability', 'Excellent — offline factors', 'Poor — grows with users'],
    ['Interpretability', 'Latent factors (opaque)', 'Intuitive: "users like you liked..."'],
    ['Cold Start', 'Moderate — needs ratings', 'Poor — needs similarity'],
    ['Recommended For', 'Production deployment', 'Explainable recommendations'],
]
story += [tbl(comp_data, [4*cm, 5.5*cm, 5.5*cm]), Spacer(1, 0.4*cm)]

story += [Paragraph('7. Key Insights', h1_s), HR()]
for b in [
    'Matrix factorisation (SVD) is the right default for sparse, large-scale rating data.',
    'RMSE and MAP@10 measure complementary things: accuracy vs ranking quality. A model can have low RMSE but poor MAP@10 if it predicts ratings accurately but ranks irrelevant items first.',
    'The Netflix dataset\'s 99.89% sparsity makes neighbourhood methods (KNN) struggle — there are too few common rated items to compute reliable user similarities.',
    'Power-law activity distribution means evaluation should weight active users carefully to avoid bias toward casual users who contribute little signal.',
]:
    story += [Paragraph(f'• {b}', bullet_s)]

story += [Spacer(1, 0.4*cm)]
story += [Paragraph('8. Future Improvements', h1_s), HR()]
for b in [
    '<b>Neural Collaborative Filtering (NCF):</b> Replace dot product with a deep neural network for non-linear interactions.',
    '<b>Hybrid System:</b> Combine SVD with content-based features (genre, year, director) to improve cold-start performance.',
    '<b>Temporal Dynamics:</b> Model how user preferences drift over time (e.g. TimeSVD++).',
    '<b>Implicit Feedback:</b> Incorporate watch time, search history, and browse behaviour beyond explicit star ratings.',
    '<b>Re-ranking:</b> Apply diversity constraints post-prediction to avoid recommending only one genre or franchise.',
]:
    story += [Paragraph(f'• {b}', bullet_s)]

story += [Spacer(1, 0.5*cm)]
story += [HR()]
story += [Paragraph(
    'All code, models, and results are available in the accompanying GitHub repository. '
    'The full pipeline is reproducible with a single command: <b>python3 run_all.py</b>.',
    S('footer', fontSize=9, textColor=MID_GREY, alignment=TA_CENTER, fontName='Helvetica-Oblique'))]

# ── Build PDF ──────────────────────────────────────────────
def header_footer(canvas, doc):
    canvas.saveState()
    # Header bar
    canvas.setFillColor(NETFLIX_RED)
    canvas.rect(0, H-1.2*cm, W, 1.2*cm, fill=1, stroke=0)
    canvas.setFillColor(colors.white)
    canvas.setFont('Helvetica-Bold', 10)
    canvas.drawString(1.5*cm, H-0.8*cm, 'Netflix Prize — Recommendation System')
    canvas.setFont('Helvetica', 9)
    canvas.drawRightString(W-1.5*cm, H-0.8*cm, 'Technical Report')
    # Footer
    canvas.setFillColor(DARK)
    canvas.setFont('Helvetica', 8)
    canvas.drawCentredString(W/2, 0.7*cm, f'Page {doc.page}')
    canvas.setFillColor(MID_GREY)
    canvas.rect(1.5*cm, 1.3*cm, W-3*cm, 0.4, fill=1, stroke=0)
    canvas.restoreState()

doc = SimpleDocTemplate(OUT, pagesize=A4,
    leftMargin=1.5*cm, rightMargin=1.5*cm,
    topMargin=1.8*cm, bottomMargin=1.8*cm)
doc.build(story, onFirstPage=header_footer, onLaterPages=header_footer)
print(f"Saved: {OUT}")
