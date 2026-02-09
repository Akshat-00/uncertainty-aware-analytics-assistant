import pandas as pd
from sqlalchemy import create_engine

# Read CSV
df = pd.read_csv("data/ecommerce.csv", parse_dates=["date"])

# Create SQLite DB file (will be created if it doesn't exist)
engine = create_engine("sqlite:///data/analytics.db", echo=False)

# Write table
df.to_sql("fact_events", engine, if_exists="replace", index=False)

print("Saved SQLite DB: data/analytics.db")
print("Table: fact_events")
print("Rows:", len(df))
print(df.head())
