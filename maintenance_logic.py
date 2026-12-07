
import pandas as pd

# Load dataset
df = pd.read_csv("data/fleet_service.csv")

# Convert columns into correct data types
df["service_date"] = pd.to_datetime(
    df["service_date"], errors="coerce"
)

df["odometer_km"] = pd.to_numeric(
    df["odometer_km"], errors="coerce"
)

df["current_km"] = pd.to_numeric(
    df["current_km"], errors="coerce"
)

# Calculate distance and time
today = pd.Timestamp.today().normalize()

df["distance_since_service"] = (
    df["current_km"] - df["odometer_km"]
)

df["days_since_service"] = (
    today - df["service_date"]
).dt.days

# Identify data errors
missing_history = (
    df["service_date"].isna() |
    df["odometer_km"].isna()
)

invalid_odometer = (
    df["current_km"] < df["odometer_km"]
)

# Identify records eligible for maintenance evaluation
valid_records = ~missing_history & ~invalid_odometer

# Apply maintenance rules
distance_due = (
    df["distance_since_service"] >= 10000
)

time_due = (
    df["days_since_service"] >= 180
)

df["maintenance_status"] = "Not Due"

df.loc[
    missing_history,
    "maintenance_status"
] = "Insufficient Service History"

df.loc[
    invalid_odometer,
    "maintenance_status"
] = "Data Error"

df.loc[
    valid_records & (distance_due | time_due),
    "maintenance_status"
] = "Due"

# Explain why the vehicle is due
df["due_reason"] = ""

df.loc[
    valid_records & distance_due,
    "due_reason"
] += "Distance limit reached; "

df.loc[
    valid_records & time_due,
    "due_reason"
] += "180-day service interval reached; "

# Display results
print("\n--- MAINTENANCE RESULTS ---")

print(
    df[
        [
            "vehicle_id",
            "distance_since_service",
            "days_since_service",
            "maintenance_status",
            "due_reason"
        ]
    ].to_string(index=False)
)

print("\n--- MAINTENANCE SUMMARY ---")

print(df["maintenance_status"].value_counts())

# Display only vehicles due for maintenance
due_vehicles = df[
    df["maintenance_status"] == "Due"
]

print("\n--- VEHICLES DUE FOR MAINTENANCE ---")

print(
    due_vehicles[
        ["vehicle_id", "vehicle_type", "due_reason"]
    ].to_string(index=False)
)

# Display data errors separately
print("\n--- DATA ERRORS ---")

print(
    df[
        df["maintenance_status"].isin(
            ["Data Error", "Insufficient Service History"]
        )
    ][
        ["vehicle_id", "maintenance_status"]
    ].to_string(index=False)
)
