
import pandas as pd

df = pd.read_csv("data/fleet_service.csv")

print("\n--- DATASET PREVIEW ---")
print(df.head())

print("\n--- TOTAL RECORDS ---")
print(len(df))

print("\n--- VEHICLE TYPES ---")
print(df["vehicle_type"].value_counts())

print("\n--- MISSING VALUES ---")
print(df.isnull().sum())

print("\n--- DATASET INFORMATION ---")
print(df.info())
