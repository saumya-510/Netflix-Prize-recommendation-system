import zipfile, os, random
import pandas as pd
random.seed(42)

TARGET = 1_500_000
reservoir = []
n_seen = 0
current_movie_id = None

print("Streaming combined_data_1 only...")
with zipfile.ZipFile('/mnt/user-data/uploads/combined_data_1_txt.zip') as zf:
    with zf.open('combined_data_1.txt') as f:
        for raw in f:
            line = raw.decode('utf-8','ignore').strip()
            if line.endswith(':'):
                current_movie_id = int(line[:-1])
            elif line and current_movie_id:
                p = line.split(',')
                if len(p)==3:
                    n_seen += 1
                    rec = (current_movie_id, int(p[0]), int(p[1]), p[2].strip())
                    if len(reservoir) < TARGET:
                        reservoir.append(rec)
                    else:
                        j = random.randint(0, n_seen-1)
                        if j < TARGET:
                            reservoir[j] = rec
                    if n_seen % 5_000_000 == 0:
                        print(f"  {n_seen:,} seen...")

print(f"Done. Seen={n_seen:,}, Sample={len(reservoir):,}")
df = pd.DataFrame(reservoir, columns=['movie_id','user_id','rating','date'])
df.to_csv('/home/claude/netflix-recsys/data/netflix_sample.csv', index=False)
print("Saved.")
