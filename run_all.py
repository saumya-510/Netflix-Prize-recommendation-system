"""
run_all.py — Run the entire pipeline end to end.
"""
import subprocess, sys, time, os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

steps = [
    ("EDA",                       "src/01_eda.py"),
    ("Preprocessing",             "src/02_preprocess.py"),
    ("Model Training",            "src/03_train_models.py"),
    ("Evaluation",                "src/04_evaluate.py"),
    ("Recommendation Generation", "src/05_recommend.py"),
]

print("=" * 58)
print("  Netflix Recommendation System — Full Pipeline")
print("=" * 58)

total_start = time.time()
for name, script in steps:
    print(f"\n[>>]  {name}...")
    t0 = time.time()
    result = subprocess.run([sys.executable, script], capture_output=True, text=True)
    elapsed = time.time() - t0
    if result.returncode == 0:
        print(f"      Done in {elapsed:.1f}s")
        for line in result.stdout.strip().split('\n'):
            if any(kw in line for kw in ['RMSE','MAP','Saved','users','ratings','Movies']):
                print(f"      {line.strip()}")
    else:
        print(f"      FAILED:\n{result.stderr[-500:]}")
        sys.exit(1)

total = time.time() - total_start
print(f"\n{'='*58}")
print(f"  Pipeline complete in {total:.1f}s")
print(f"  Plots   : plots/")
print(f"  Results : results/metrics.json")
print(f"  Report  : report/Technical_Report.pdf")
print("=" * 58)