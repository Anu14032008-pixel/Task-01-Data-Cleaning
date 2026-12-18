import pandas as pd, numpy as np
rng = np.random.default_rng(42)

# ---- 1. Build a messy "city bike rentals" style dataset (stand-in for a public one) ----
n = 300
raw = pd.DataFrame({
    "rental_id": range(1, n+1),
    "start_date": pd.date_range("2026-01-01", periods=n, freq="6h").strftime("%d/%m/%Y").astype(object),
    "station": rng.choice(["Central", "central ", "CENTRAL", "Harbour", "harbour", "Park Lane", "Park lane"], n),
    "duration_min": rng.integers(3, 90, n).astype(object),
    "price": [f"${x:.2f}" for x in rng.uniform(1, 15, n)],
    "member": rng.choice(["Yes", "No", "Y", "N", "yes", None], n),
    "rider_age": rng.integers(16, 70, n).astype(object),
})
raw.loc[rng.choice(n, 15, replace=False), "duration_min"] = np.nan
raw.loc[rng.choice(n, 20, replace=False), "rider_age"] = np.nan
raw.loc[rng.choice(n, 5, replace=False), "rider_age"] = 999          # impossible age
raw.loc[rng.choice(n, 6, replace=False), "price"] = "N/A"
raw.loc[rng.choice(n, 4, replace=False), "duration_min"] = "unknown"
raw = pd.concat([raw, raw.sample(12, random_state=1)], ignore_index=True)  # exact duplicates
raw.to_csv("messy_data.csv", index=False)

# ---- 2. Clean, logging every decision ----
log = []
df = pd.read_csv("messy_data.csv")
log.append(f"Start: {df.shape[0]} rows, {df.shape[1]} columns.")

before = len(df); df = df.drop_duplicates()
log.append(f"Duplicates: removed {before-len(df)} fully identical rows (kept first).")

df["start_date"] = pd.to_datetime(df["start_date"], format="%d/%m/%Y", errors="coerce")
log.append(f"start_date: text -> datetime (day-first). Unparseable: {df['start_date'].isna().sum()}.")

df["station"] = df["station"].str.strip().str.title()
log.append(f"station: trimmed and standardised case; {df['station'].nunique()} stations remain.")

df["duration_min"] = pd.to_numeric(df["duration_min"], errors="coerce")
log.append("duration_min: text -> number; 'unknown' became missing.")
med = df["duration_min"].median()
n_dur = df["duration_min"].isna().sum()
df["duration_min"] = df["duration_min"].fillna(med).astype(int)
log.append(f"duration_min: filled {n_dur} missing with median ({med:.0f}); median is robust to outliers.")

df["price"] = pd.to_numeric(df["price"].astype(str).str.replace("$", "", regex=False), errors="coerce")
n_pr = df["price"].isna().sum()
df = df.dropna(subset=["price"])
log.append(f"price: stripped '$', text -> float. Dropped {n_pr} rows with no price (can't be guessed, core field).")

df["member"] = df["member"].str.strip().str.lower().map({"yes": True, "y": True, "no": False, "n": False})
n_m = df["member"].isna().sum()
df["member"] = df["member"].astype("boolean")
log.append(f"member: Yes/Y/yes/No/N -> boolean. {n_m} blanks left as missing (not assumed).")

bad = (df["rider_age"] > 100) | (df["rider_age"] < 10)
df.loc[bad, "rider_age"] = np.nan
log.append(f"rider_age: {bad.sum()} impossible values (e.g. 999) set to missing.")
mage = df["rider_age"].median()
n_age = df["rider_age"].isna().sum()
df["rider_age"] = df["rider_age"].fillna(mage).astype(int)
log.append(f"rider_age: filled {n_age} missing with median ({mage:.0f}).")

df = df.reset_index(drop=True)
df.to_csv("cleaned_data.csv", index=False)
log.append(f"End: {df.shape[0]} rows, {df.shape[1]} columns.")

note = "# Data cleaning note\n\n**Dataset:** synthetic city bike-rental data (messy_data.csv), built to contain typical real-world problems.\n**Files:** messy_data.csv (input), cleaned_data.csv (output), clean_data.py (reproduces everything).\n\n## Decisions\n\n" + "\n".join(f"{i}. {l}" for i, l in enumerate(log, 1))
note += "\n\n## Trade-offs\n- Median fill keeps rows but shrinks variance; for modelling, flag imputed values instead.\n- Dropping unpriced rows loses data but avoids invented money values.\n- Final dtypes: " + ", ".join(f"{c}={t}" for c, t in df.dtypes.astype(str).items()) + "\n"
open("README_cleaning_note.md", "w").write(note)
print(note)
