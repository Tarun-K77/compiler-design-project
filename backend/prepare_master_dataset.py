import os, glob, pandas as pd

ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA_DIR = os.path.join(ROOT, "data")
OUT = os.path.join(DATA_DIR, "master_balanced.csv")
csvs = glob.glob(os.path.join(DATA_DIR, "*.csv"))

def normalize_url(u):
    if not isinstance(u, str): return ""
    u = u.strip()
    if not u.startswith("http://") and not u.startswith("https://"):
        u = "http://" + u
    return u

rows = []
for f in csvs:
    try: df = pd.read_csv(f, low_memory=False)
    except: continue
    url_col = next((c for c in ['url','URL','link','domain','domain_name','webaddress','website'] if c in df.columns), df.columns[0])
    label_col = next((c for c in ['label','class','is_phishing','phish','target'] if c in df.columns), None)
    for _, r in df.iterrows():
        u = normalize_url(r.get(url_col, ""))
        lab = None
        if label_col:
            v = r.get(label_col)
            if pd.isna(v): lab=None
            else:
                try: lab=int(v)
                except:
                    s=str(v).lower()
                    if s in ['phishing','1','true','malicious','bad','yes']: lab=1
                    elif s in ['legitimate','0','false','benign','good','no']: lab=0
        rows.append({"url": u, "label": lab})

master = pd.DataFrame(rows)
master = master[master['url'].str.len()>6].drop_duplicates(subset=['url'])
master_known = master[master['label'].notnull()]
pos = master_known[master_known['label']==1]
neg = master_known[master_known['label']==0]
n = min(len(pos), len(neg))
sampled = pd.concat([pos.sample(n, random_state=42), neg.sample(n, random_state=42)])
sampled = sampled.sample(frac=1, random_state=42).reset_index(drop=True)
sampled.to_csv(OUT, index=False)
print("Saved master_balanced.csv to", OUT)
