# Netflix Prize — Recommendation System

A full-stack recommendation engine built on the **real Netflix Prize dataset**, implementing SVD Matrix Factorization and User-Based Collaborative Filtering, evaluated with RMSE and MAP@10.

---

## Results (Real Netflix Prize Data)

| Model | RMSE | MAE | MAP@10 | Precision@10 | Recall@10 |
|---|---|---|---|---|---|
| **SVD (Matrix Factorization)** | **0.9640** | **0.7612** | **0.7936** | **0.2804** | **0.9959** |
| KNN User-Based CF | 1.0175 | 0.8063 | 0.7356 | 0.2798 | 0.9945 |

SVD wins on all 5 metrics. RMSE 5.2% lower, MAP@10 7.9% higher than KNN.

---

## Repository Structure

```
netflix-recsys/
├── data/
│   ├── parse_one.py              <- Streams & samples from real Netflix zip files
│   ├── netflix_sample.csv        <- 1.5M ratings (sampled from real data)
│   ├── netflix_filtered.csv      <- Filtered dataset
│   └── movies.csv                <- 17,770 movie titles + years
├── src/
│   ├── 01_eda.py                 <- EDA -> 4 plots
│   ├── 02_preprocess.py          <- Filter + train/test split
│   ├── 03_train_models.py        <- Train SVD + KNN
│   ├── 04_evaluate.py            <- RMSE, MAE, MAP@10, Precision, Recall
│   └── 05_recommend.py           <- Top-10 recommendations + analysis
├── models/                       <- Saved .pkl model files
├── plots/                        <- 10 publication-quality PNG plots
├── results/                      <- metrics.json, recommendations.json
├── report/
│   ├── Technical_Report.pdf      <- 10-page technical report (Deliverable 1)
│   ├── Presentation.pptx         <- 8-slide presentation (Deliverable 3)
│   ├── generate_report.py        <- Regenerates the PDF
│   └── generate_presentation.js  <- Regenerates the PPTX
├── run_all.py                    <- Runs entire pipeline
├── requirements.txt
└── README.md
```

---

## Setup & Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Get the dataset
Download from Kaggle: https://www.kaggle.com/datasets/netflix-inc/netflix-prize-data
Place `combined_data_1.txt` and `movie_titles.csv` in the `data/` folder.

### 3. Parse the real data
```bash
python3 data/parse_one.py
```

### 4. Run the full pipeline
```bash
python3 run_all.py
```

Or run steps individually:
```bash
cd src
python3 01_eda.py
python3 02_preprocess.py
python3 03_train_models.py
python3 04_evaluate.py
python3 05_recommend.py
```

---

## Models

**SVD — Matrix Factorization**
R ≈ P × Q^T where P=user factors, Q=movie factors.
r_hat(u,i) = mu + b_u + b_i + P[u] · Q[i]
Parameters: n_factors=150, n_epochs=30, lr=0.005, reg=0.02

**KNN With Means — User-Based CF**
Finds 40 most similar users (cosine similarity), predicts via mean-adjusted weighted average.

---

## Evaluation

Train/test split: 80/20, random_state=42
MAP@10 relevance threshold: rating >= 3.5 (as required by problem statement)

---

## Deliverables

| # | File | Description |
|---|---|---|
| 1 | report/Technical_Report.pdf | 10-page PDF report |
| 2 | This repository | Source code + docs |
| 3 | report/Presentation.pptx | 8-slide presentation |
