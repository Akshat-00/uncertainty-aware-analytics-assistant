import os
import numpy as np
import pandas as pd

np.random.seed(42)

# ---------------- config ----------------
DAYS = 180
START_DATE = "2025-08-01"

regions = ["NA", "EU", "APAC"]
channels = ["Organic", "Paid", "Email", "Social"]
categories = ["A", "B", "C", "D"]

os.makedirs("data", exist_ok=True)

# ---------------- base grid ----------------
dates = pd.date_range(START_DATE, periods=DAYS, freq="D")

df = pd.MultiIndex.from_product(
    [dates, regions, channels, categories],
    names=["date", "region", "channel", "product_category"]
).to_frame(index=False)

# ---------------- sessions ----------------
channel_mult = {"Organic": 1.0, "Paid": 1.4, "Email": 0.6, "Social": 0.8}
region_mult = {"NA": 1.2, "EU": 1.0, "APAC": 0.9}

base_sessions = 200

df["sessions_mean"] = (
    base_sessions
    * df["channel"].map(channel_mult)
    * df["region"].map(region_mult)
)

# weekend effect
df["dow"] = df["date"].dt.dayofweek
df["sessions_mean"] *= np.where(df["dow"] >= 5, 1.25, 1.0)

noise = np.random.normal(1.0, 0.15, size=len(df))
df["sessions"] = (df["sessions_mean"] * noise).clip(0).round().astype(int)

# ---------------- conversion + orders ----------------
base_cvr = {"Organic": 0.035, "Paid": 0.028, "Email": 0.045, "Social": 0.025}
cat_mult = {"A": 1.0, "B": 0.9, "C": 1.1, "D": 0.8}

df["cvr"] = df["channel"].map(base_cvr) * df["product_category"].map(cat_mult)
df["cvr"] *= np.random.normal(1.0, 0.08, size=len(df))
df["cvr"] = df["cvr"].clip(0.001, 0.20)

df["orders"] = np.random.binomial(df["sessions"], df["cvr"])

# ---------------- revenue ----------------
aov_mean = {"A": 55, "B": 40, "C": 70, "D": 30}
df["aov"] = df["product_category"].map(aov_mean) * np.random.normal(1.0, 0.10, size=len(df))
df["aov"] = df["aov"].clip(5, None)

df["revenue"] = (df["orders"] * df["aov"]).round(2)

# ---------------- inject uncertainty cases ----------------
# low volume slice
mask_low = (df["region"] == "APAC") & (df["channel"] == "Email") & (df["product_category"] == "D")
df.loc[mask_low, "sessions"] = (df.loc[mask_low, "sessions"] * 0.15).round().astype(int)
df.loc[mask_low, "orders"] = np.random.binomial(df.loc[mask_low, "sessions"], 0.03)
df.loc[mask_low, "revenue"] = (df.loc[mask_low, "orders"] * df.loc[mask_low, "aov"]).round(2)

# missing days
gap_dates = np.random.choice(dates, size=20, replace=False)
df = df[~((df["region"] == "EU") & (df["channel"] == "Social") & (df["date"].isin(gap_dates)))]

# promo spike
spike_day = dates[120]
mask_spike = (df["date"] == spike_day) & (df["region"] == "NA") & (df["channel"] == "Paid")
df.loc[mask_spike, "sessions"] *= 3
df.loc[mask_spike, "orders"] = np.random.binomial(df.loc[mask_spike, "sessions"], 0.05)
df.loc[mask_spike, "revenue"] = (df.loc[mask_spike, "orders"] * df.loc[mask_spike, "aov"] * 1.1).round(2)

# cleanup
df = df.drop(columns=["sessions_mean", "dow"]).reset_index(drop=True)

df.to_csv("data/ecommerce.csv", index=False)

print("Saved data/ecommerce.csv")
print(df.head())
