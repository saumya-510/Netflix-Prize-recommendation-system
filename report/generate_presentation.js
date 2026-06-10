const pptxgen = require("pptxgenjs");
const fs = require("fs");
const path = require("path");

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9";
pres.title  = "Netflix Prize Recommendation System";

// ── Palette (Netflix-inspired dark theme) ──────────────────
const C = {
  red:       "E50914",
  dark:      "141414",
  darkCard:  "1C1C1C",
  medCard:   "282828",
  white:     "FFFFFF",
  lightGrey: "B3B3B3",
  midGrey:   "808080",
  green:     "46D369",
  blue:      "4472C4",
};

const PLOTS = "/home/claude/netflix-recsys/plots";

function makeShadow() {
  return { type: "outer", color: "000000", blur: 8, offset: 3, angle: 45, opacity: 0.30 };
}

function card(slide, x, y, w, h, fillColor) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h,
    fill: { color: fillColor || C.darkCard },
    rectRadius: 0.08,
    shadow: makeShadow(),
  });
}

// ═══════════════════════════════════════════════════════════
// SLIDE 1 — Title
// ═══════════════════════════════════════════════════════════
{
  const sl = pres.addSlide();
  sl.background = { color: C.dark };

  // Big red accent
  sl.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 2.1, w: 10, h: 0.06, fill: { color: C.red },
  });
  sl.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 3.48, w: 10, h: 0.06, fill: { color: C.red },
  });

  sl.addText("NETFLIX PRIZE", {
    x: 0.5, y: 0.5, w: 9, h: 0.8,
    fontSize: 44, fontFace: "Arial", bold: true, color: C.red,
    align: "center", margin: 0,
  });
  sl.addText("Recommendation System", {
    x: 0.5, y: 1.3, w: 9, h: 0.75,
    fontSize: 28, fontFace: "Arial", bold: false, color: C.white,
    align: "center", margin: 0,
  });
  sl.addText("Technical Presentation", {
    x: 0.5, y: 2.25, w: 9, h: 0.5,
    fontSize: 14, fontFace: "Arial", color: C.lightGrey,
    align: "center", margin: 0, italic: true,
  });

  // Stats row
  const statItems = [
    ["1.5M+", "Ratings"],
    ["322K+", "Users"],
    ["4,496", "Movies"],
    ["99.9%", "Sparsity"],
  ];
  statItems.forEach(([val, lbl], i) => {
    const x = 0.6 + i * 2.2;
    card(sl, x, 3.65, 1.9, 1.5, C.darkCard);
    sl.addText(val, {
      x: x, y: 3.72, w: 1.9, h: 0.72,
      fontSize: 28, fontFace: "Arial", bold: true, color: C.red,
      align: "center", margin: 0,
    });
    sl.addText(lbl, {
      x: x, y: 4.45, w: 1.9, h: 0.4,
      fontSize: 11, fontFace: "Arial", color: C.lightGrey,
      align: "center", margin: 0,
    });
  });

  sl.addNotes("Welcome. This presentation covers our Netflix Prize recommendation system. Dataset: 1.5M ratings sampled from real Netflix Prize data (file 1). Two models compared: SVD and KNN.");
}

// ═══════════════════════════════════════════════════════════
// SLIDE 2 — Problem & Dataset
// ═══════════════════════════════════════════════════════════
{
  const sl = pres.addSlide();
  sl.background = { color: C.dark };

  sl.addText("Problem Overview", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 30, fontFace: "Arial", bold: true, color: C.white, margin: 0,
  });
  sl.addText("SLIDE 2 / 8", {
    x: 8.5, y: 0.2, w: 1.2, h: 0.4,
    fontSize: 9, fontFace: "Arial", color: C.midGrey, align: "right", margin: 0,
  });

  // Two columns
  // Left: challenge cards
  const challenges = [
    ["🎯", "Goal", "Learn user preferences from 1.5M historical ratings and generate personalised Top-10 recommendations"],
    ["🕳", "Sparsity", "99.89% of the user–movie matrix is unobserved — the core challenge of collaborative filtering"],
    ["⚡", "Scale", "100M+ ratings in the full dataset; 480K users; 17,770 movies"],
    ["❄️", "Cold Start", "New users with few ratings receive popularity-biased recommendations"],
  ];

  challenges.forEach(([icon, title, desc], i) => {
    const y = 0.9 + i * 1.1;
    card(sl, 0.4, y, 4.7, 0.95, C.darkCard);
    sl.addText(`${icon}  ${title}`, {
      x: 0.6, y: y + 0.06, w: 4.4, h: 0.35,
      fontSize: 13, fontFace: "Arial", bold: true, color: C.red, margin: 0,
    });
    sl.addText(desc, {
      x: 0.6, y: y + 0.42, w: 4.4, h: 0.48,
      fontSize: 10, fontFace: "Arial", color: C.lightGrey, margin: 0, lineSpacingMultiple: 1.1,
    });
  });

  // Rating distribution - static pre-rendered chart
  if (fs.existsSync(`${PLOTS}/rating_dist_chart.png`)) {
    card(sl, 5.5, 0.9, 4.1, 4.35, C.darkCard);
    sl.addText("Rating Distribution", {
      x: 5.7, y: 1.05, w: 3.7, h: 0.4,
      fontSize: 13, fontFace: "Arial", bold: true, color: C.white, align: "center", margin: 0,
    });
    sl.addImage({ path: `${PLOTS}/rating_dist_chart.png`, x: 5.6, y: 1.5, w: 3.8, h: 3.3 });
  }

  sl.addNotes("The main challenge is sparsity. Each user has rated only a tiny fraction of all movies. We use 1.5M ratings from the real Netflix Prize dataset.");
}

// ═══════════════════════════════════════════════════════════
// SLIDE 3 — EDA Key Insights
// ═══════════════════════════════════════════════════════════
{
  const sl = pres.addSlide();
  sl.background = { color: C.dark };

  sl.addText("Key EDA Insights", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 30, fontFace: "Arial", bold: true, color: C.white, margin: 0,
  });
  sl.addText("SLIDE 3 / 8", {
    x: 8.5, y: 0.2, w: 1.2, h: 0.4,
    fontSize: 9, fontFace: "Arial", color: C.midGrey, align: "right", margin: 0,
  });

  // EDA overview image (left)
  if (fs.existsSync(`${PLOTS}/01_eda_overview.png`)) {
    sl.addImage({ path: `${PLOTS}/01_eda_overview.png`, x: 0.3, y: 0.85, w: 6.0, h: 3.7 });
  }

  // Insight callouts (right)
  const insights = [
    { color: C.red,   label: "Ratings Skew",  val: "68.6% are 3–4★" },
    { color: C.green, label: "Power Users",   val: "Top 10% hold 50%+ of ratings" },
    { color: C.blue,  label: "Popularity",    val: "Top 1% movies dominate" },
    { color: "ED7D31",label: "Sparsity",       val: "99.89% matrix unfilled" },
    { color: "7030A0",label: "Time Range",     val: "1999–2005 (6 years)" },
  ];
  insights.forEach((ins, i) => {
    const y = 0.88 + i * 0.85;
    card(sl, 6.5, y, 3.2, 0.72, C.darkCard);
    sl.addShape(pres.shapes.OVAL, {
      x: 6.6, y: y + 0.16, w: 0.4, h: 0.4,
      fill: { color: ins.color },
    });
    sl.addText(ins.label, {
      x: 7.1, y: y + 0.08, w: 2.5, h: 0.3,
      fontSize: 11, fontFace: "Arial", bold: true, color: C.white, margin: 0,
    });
    sl.addText(ins.val, {
      x: 7.1, y: y + 0.38, w: 2.5, h: 0.28,
      fontSize: 10, fontFace: "Arial", color: C.lightGrey, margin: 0,
    });
  });

  sl.addNotes("EDA revealed strong power-law patterns in both user activity and movie popularity. This informs our filtering strategy: we keep only users with ≥20 ratings and movies with ≥50 ratings.");
}

// ═══════════════════════════════════════════════════════════
// SLIDE 4 — Approach / Methodology
// ═══════════════════════════════════════════════════════════
{
  const sl = pres.addSlide();
  sl.background = { color: C.dark };

  sl.addText("Approach", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 30, fontFace: "Arial", bold: true, color: C.white, margin: 0,
  });
  sl.addText("SLIDE 4 / 8", {
    x: 8.5, y: 0.2, w: 1.2, h: 0.4,
    fontSize: 9, fontFace: "Arial", color: C.midGrey, align: "right", margin: 0,
  });

  // Pipeline steps
  const steps = [
    { num: "1", title: "Data Ingestion", desc: "Stream & reservoir-sample\n1.5M ratings from real data" },
    { num: "2", title: "Filter", desc: "Keep users ≥20 ratings\nMovies ≥50 ratings" },
    { num: "3", title: "Split", desc: "80% train / 20% test\nrandom_state = 42" },
    { num: "4", title: "Train Models", desc: "SVD + KNN\nvia Surprise library" },
    { num: "5", title: "Evaluate", desc: "RMSE + MAP@10\n(threshold = 3.5★)" },
  ];

  steps.forEach((step, i) => {
    const x = 0.4 + i * 1.88;
    // Box
    sl.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x, y: 1.1, w: 1.7, h: 2.3,
      fill: { color: i === 3 ? "2A0A0A" : C.darkCard },
      line: { color: i === 3 ? C.red : "333333", width: i === 3 ? 2 : 0.5 },
      rectRadius: 0.08,
    });
    // Number circle
    sl.addShape(pres.shapes.OVAL, {
      x: x + 0.6, y: 1.2, w: 0.5, h: 0.5,
      fill: { color: C.red },
    });
    sl.addText(step.num, {
      x: x + 0.6, y: 1.22, w: 0.5, h: 0.48,
      fontSize: 14, fontFace: "Arial", bold: true, color: C.white,
      align: "center", valign: "middle", margin: 0,
    });
    sl.addText(step.title, {
      x: x + 0.07, y: 1.8, w: 1.56, h: 0.38,
      fontSize: 11, fontFace: "Arial", bold: true, color: C.white,
      align: "center", margin: 0,
    });
    sl.addText(step.desc, {
      x: x + 0.07, y: 2.2, w: 1.56, h: 1.0,
      fontSize: 9.5, fontFace: "Arial", color: C.lightGrey,
      align: "center", margin: 0, lineSpacingMultiple: 1.3,
    });

    // Arrow between steps
    if (i < steps.length - 1) {
      sl.addShape(pres.shapes.LINE, {
        x: x + 1.7, y: 2.25, w: 0.18, h: 0,
        line: { color: C.red, width: 2 },
      });
    }
  });

  // Two model cards below
  const models = [
    {
      title: "Model A — SVD",
      sub:   "Matrix Factorization",
      desc:  "R ≈ P × Qᵀ\nLearns user & movie latent factors\nTrained via SGD (n_factors=150, epochs=30)\nScales well, handles sparsity best",
      color: C.red,
    },
    {
      title: "Model B — KNN With Means",
      sub:   "User-Based Collaborative Filtering",
      desc:  "Find 40 most similar users\nCosine similarity on rating vectors\nMean-adjusted weighted average\nMore interpretable but slower",
      color: C.blue,
    },
  ];
  models.forEach((m, i) => {
    const x = 0.4 + i * 4.8;
    card(sl, x, 3.65, 4.4, 1.7, C.darkCard);
    sl.addShape(pres.shapes.ROUNDED_RECTANGLE, {
      x: x + 0.05, y: 3.65, w: 4.3, h: 0.38,
      fill: { color: m.color }, rectRadius: 0.04,
    });
    sl.addText(m.title, {
      x: x + 0.1, y: 3.68, w: 4.2, h: 0.32,
      fontSize: 12, fontFace: "Arial", bold: true, color: C.white,
      align: "center", margin: 0,
    });
    sl.addText(m.sub, {
      x: x + 0.1, y: 4.06, w: 4.2, h: 0.3,
      fontSize: 10, fontFace: "Arial", color: m.color, italic: true,
      align: "center", margin: 0,
    });
    sl.addText(m.desc, {
      x: x + 0.2, y: 4.38, w: 4.0, h: 0.9,
      fontSize: 9.5, fontFace: "Arial", color: C.lightGrey,
      lineSpacingMultiple: 1.3, margin: 0,
    });
  });

  sl.addNotes("We compare two fundamentally different approaches. SVD is the industry standard for matrix factorization. KNN is a classical neighbourhood method — more explainable but less scalable.");
}

// ═══════════════════════════════════════════════════════════
// SLIDE 5 — Results: Metrics
// ═══════════════════════════════════════════════════════════
{
  const sl = pres.addSlide();
  sl.background = { color: C.dark };

  sl.addText("Experimental Results", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 30, fontFace: "Arial", bold: true, color: C.white, margin: 0,
  });
  sl.addText("SLIDE 5 / 8", {
    x: 8.5, y: 0.2, w: 1.2, h: 0.4,
    fontSize: 9, fontFace: "Arial", color: C.midGrey, align: "right", margin: 0,
  });

  // Big metric callouts
  const metricCards = [
    { label: "RMSE\nSVD",     val: "0.9640", sub: "vs 1.0175 (KNN)", color: C.red,   good: true  },
    { label: "MAP@10\nSVD",   val: "0.7936", sub: "vs 0.7356 (KNN)", color: C.green, good: true  },
    { label: "MAE\nSVD",      val: "0.7612", sub: "Mean abs error",   color: C.blue,  good: false },
    { label: "Precision@10\nSVD", val: "0.2804", sub: "28% relevant in Top-10", color: "ED7D31", good: false },
  ];
  metricCards.forEach((mc, i) => {
    const x = 0.35 + i * 2.35;
    card(sl, x, 0.88, 2.1, 1.5, C.darkCard);
    sl.addText(mc.val, {
      x: x, y: 0.95, w: 2.1, h: 0.7,
      fontSize: 34, fontFace: "Arial", bold: true, color: mc.color,
      align: "center", margin: 0,
    });
    sl.addText(mc.label, {
      x: x, y: 1.65, w: 2.1, h: 0.38,
      fontSize: 10, fontFace: "Arial", bold: true, color: C.white,
      align: "center", margin: 0,
    });
    sl.addText(mc.sub, {
      x: x, y: 2.04, w: 2.1, h: 0.28,
      fontSize: 8.5, fontFace: "Arial", color: C.lightGrey,
      align: "center", margin: 0,
    });
  });

  // Comparison chart
  sl.addImage({ path: `${PLOTS}/chart_comparison.png`, x: 0.35, y: 2.55, w: 5.8, h: 2.8 });

  // Interpretation card
  card(sl, 6.4, 2.55, 3.3, 2.8, C.darkCard);
  sl.addText("Interpretation", {
    x: 6.5, y: 2.65, w: 3.1, h: 0.35,
    fontSize: 12, fontFace: "Arial", bold: true, color: C.red, margin: 0,
  });
  const interp = [
    "SVD wins on all 5 metrics",
    "RMSE 5.2% better than KNN",
    "MAP@10 7.9% better than KNN",
    "RMSE measures rating accuracy",
    "MAP@10 measures ranking quality",
    "Both metrics matter for real systems",
  ];
  sl.addText(interp.map((t, i) => ({
    text: t, options: { bullet: true, breakLine: i < interp.length - 1, color: C.lightGrey }
  })), { x: 6.5, y: 3.05, w: 3.1, h: 2.1, fontSize: 10, fontFace: "Arial", margin: 0, paraSpaceAfter: 4 });

  sl.addNotes("SVD outperforms KNN on every metric. RMSE measures how close our rating predictions are to actual ratings. MAP@10 measures whether the top-10 recommendation list contains truly relevant items.");
}

// ═══════════════════════════════════════════════════════════
// SLIDE 6 — Recommendation Examples
// ═══════════════════════════════════════════════════════════
{
  const sl = pres.addSlide();
  sl.background = { color: C.dark };

  sl.addText("Recommendation Examples", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 30, fontFace: "Arial", bold: true, color: C.white, margin: 0,
  });
  sl.addText("SLIDE 6 / 8", {
    x: 8.5, y: 0.2, w: 1.2, h: 0.4,
    fontSize: 9, fontFace: "Arial", color: C.midGrey, align: "right", margin: 0,
  });

  if (fs.existsSync(`${PLOTS}/09_recommendation_cards.png`)) {
    sl.addImage({ path: `${PLOTS}/09_recommendation_cards.png`, x: 0.3, y: 0.85, w: 9.4, h: 4.65 });
  }

  sl.addNotes("Three user types: Power User A has 126 ratings and gets diverse personalised recommendations. Power User B gets a completely different set, showing genuine personalisation. Sparse user gets globally popular safe choices — expected cold-start behaviour.");
}

// ═══════════════════════════════════════════════════════════
// SLIDE 7 — Model Comparison
// ═══════════════════════════════════════════════════════════
{
  const sl = pres.addSlide();
  sl.background = { color: C.dark };

  sl.addText("Model Comparison", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 30, fontFace: "Arial", bold: true, color: C.white, margin: 0,
  });
  sl.addText("SLIDE 7 / 8", {
    x: 8.5, y: 0.2, w: 1.2, h: 0.4,
    fontSize: 9, fontFace: "Arial", color: C.midGrey, align: "right", margin: 0,
  });

  // Table
  const tableData = [
    [
      { text: "Criterion",     options: { fill: { color: C.red },   color: C.white, bold: true } },
      { text: "SVD",           options: { fill: { color: C.red },   color: C.white, bold: true } },
      { text: "KNN User-Based",options: { fill: { color: C.red },   color: C.white, bold: true } },
    ],
    ["RMSE",           "0.9640  ✓", "1.0175"],
    ["MAP@10",         "0.7936  ✓", "0.7356"],
    ["Training Time",  "~2 sec",    "~3 sec"],
    ["Prediction",     "O(1) dot product", "O(k) lookup"],
    ["Scalability",    "Excellent", "Moderate"],
    ["Interpretability","Opaque (latent)", "Intuitive: similar users"],
    ["Cold Start",     "Moderate", "Poor"],
    ["Recommended For","Production","Explainability"],
  ];

  sl.addTable(tableData, {
    x: 0.4, y: 0.88, w: 9.2, h: 4.1,
    colW: [2.8, 3.2, 3.2],
    border: { pt: 0.5, color: "333333" },
    fill: { color: C.darkCard },
    color: C.lightGrey,
    fontFace: "Arial",
    fontSize: 11,
    align: "center",
    valign: "middle",
  });

  sl.addNotes("SVD is clearly better for production use. KNN is more interpretable (you can explain 'users like you also watched X') which can be valuable for a hybrid system or for building user trust.");
}

// ═══════════════════════════════════════════════════════════
// SLIDE 8 — Conclusion & Future Work
// ═══════════════════════════════════════════════════════════
{
  const sl = pres.addSlide();
  sl.background = { color: C.dark };

  sl.addText("Conclusions & Future Work", {
    x: 0.5, y: 0.2, w: 9, h: 0.55,
    fontSize: 30, fontFace: "Arial", bold: true, color: C.white, margin: 0,
  });
  sl.addText("SLIDE 8 / 8", {
    x: 8.5, y: 0.2, w: 1.2, h: 0.4,
    fontSize: 9, fontFace: "Arial", color: C.midGrey, align: "right", margin: 0,
  });

  // Left: conclusions
  card(sl, 0.4, 0.88, 4.5, 4.35, C.darkCard);
  sl.addText("Key Conclusions", {
    x: 0.55, y: 0.98, w: 4.2, h: 0.38,
    fontSize: 14, fontFace: "Arial", bold: true, color: C.red, margin: 0,
  });
  const conclusions = [
    "SVD achieves RMSE 0.964 and MAP@10 0.794 — outperforming KNN on all metrics",
    "Matrix factorization handles 99.9% sparsity far better than neighbourhood methods",
    "Power-law user activity distribution is a key challenge: top 10% of users hold 50%+ of ratings",
    "Cold-start users receive globally popular fallbacks — a known limitation requiring hybrid approaches",
    "RMSE and MAP@10 measure complementary qualities: accuracy vs ranking",
  ];
  sl.addText(conclusions.map((t, i) => ({
    text: t, options: { bullet: true, breakLine: i < conclusions.length - 1, color: C.lightGrey }
  })), { x: 0.55, y: 1.42, w: 4.2, h: 3.6, fontSize: 10.5, fontFace: "Arial", margin: 0, paraSpaceAfter: 6 });

  // Right: future improvements
  card(sl, 5.1, 0.88, 4.55, 4.35, C.darkCard);
  sl.addText("Future Improvements", {
    x: 5.25, y: 0.98, w: 4.25, h: 0.38,
    fontSize: 14, fontFace: "Arial", bold: true, color: C.green, margin: 0,
  });
  const future = [
    ["Neural CF (NCF)", "Deep learning for non-linear user-item interactions"],
    ["Hybrid System",   "Combine SVD + content features (genre, director)"],
    ["Temporal SVD++",  "Model how preferences evolve over time"],
    ["Implicit Feedback","Use watch time and browse patterns beyond ratings"],
    ["Re-ranking",      "Apply diversity constraints to avoid genre bubbles"],
  ];
  future.forEach(([title, desc], i) => {
    const y = 1.42 + i * 0.76;
    sl.addShape(pres.shapes.OVAL, {
      x: 5.3, y: y + 0.04, w: 0.28, h: 0.28,
      fill: { color: C.green },
    });
    sl.addText(title, {
      x: 5.65, y: y, w: 3.8, h: 0.3,
      fontSize: 11, fontFace: "Arial", bold: true, color: C.white, margin: 0,
    });
    sl.addText(desc, {
      x: 5.65, y: y + 0.3, w: 3.8, h: 0.35,
      fontSize: 9.5, fontFace: "Arial", color: C.lightGrey, margin: 0,
    });
  });

  sl.addNotes("In summary: SVD is the clear winner and a solid production baseline. The main directions for improvement are Neural CF, hybrid content-based filtering, and cold-start handling.");
}

// ── Write file ─────────────────────────────────────────────
const outPath = "/home/claude/netflix-recsys/report/Presentation.pptx";
pres.writeFile({ fileName: outPath })
  .then(() => console.log(`Saved: ${outPath}`))
  .catch(e  => { console.error(e); process.exit(1); });
