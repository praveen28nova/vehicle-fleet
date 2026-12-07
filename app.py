
import streamlit as st
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="Vehicle Fleet Maintenance Advisor",
    page_icon="🚗",
    layout="wide"
)

st.title("🚗 Vehicle Fleet Maintenance Advisor")
st.write("Monitor vehicle servicing, maintenance status and costs.")

# Required columns
REQUIRED_COLUMNS = [
    "vehicle_id",
    "vehicle_type",
    "service_date",
    "odometer_km",
    "current_km",
    "service_type",
    "cost"
]

# Upload CSV
uploaded_file = st.file_uploader(
    "Upload Fleet Service CSV",
    type=["csv"]
)

# Load uploaded file or sample dataset
try:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.success("Uploaded CSV successfully!")
    else:
        df = pd.read_csv("data/fleet_service.csv")
        st.info("Using the sample fleet dataset.")

    # Validate columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing_columns:
        st.error(f"Missing columns: {missing_columns}")
        st.stop()

    if df.empty:
        st.error("The uploaded CSV is empty.")
        st.stop()

    # Convert data types
    df["service_date"] = pd.to_datetime(
        df["service_date"], errors="coerce"
    )

    for col in ["odometer_km", "current_km", "cost"]:
        df[col] = pd.to_numeric(
            df[col], errors="coerce"
        )

    # Calculate maintenance values
    today = pd.Timestamp.today().normalize()

    df["distance_since_service"] = (
        df["current_km"] - df["odometer_km"]
    )

    df["days_since_service"] = (
        today - df["service_date"]
    ).dt.days

    # Identify invalid records
    missing_history = (
        df["service_date"].isna()
        | df["odometer_km"].isna()
    )

    invalid_odometer = (
        df["current_km"].isna()
        | (
            df["current_km"].notna()
            & df["odometer_km"].notna()
            & (df["current_km"] < df["odometer_km"])
        )
    )

    # Apply maintenance rules
    valid_records = ~(
        missing_history | invalid_odometer
    )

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

    # Generate reasons
    df["due_reason"] = ""

    df.loc[
        valid_records & distance_due,
        "due_reason"
    ] += "Distance limit reached; "

    df.loc[
        valid_records & time_due,
        "due_reason"
    ] += "180-day service interval reached; "

    # Dataset preview
    st.subheader("📋 Dataset Preview")
    st.dataframe(df, use_container_width=True)

    # Calculate summary
    total = len(df)

    due = int(
        (df["maintenance_status"] == "Due").sum()
    )

    not_due = int(
        (df["maintenance_status"] == "Not Due").sum()
    )

    errors = int(
        df["maintenance_status"].isin(
            ["Data Error", "Insufficient Service History"]
        ).sum()
    )

    # Dashboard metrics
    st.subheader("📊 Fleet Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Vehicles", total)
    col2.metric("Maintenance Due", due)
    col3.metric("Not Due", not_due)
    col4.metric("Data Errors", errors)

    # Due list
    st.subheader("🔧 Vehicles Due for Maintenance")

    due_df = df[
        df["maintenance_status"] == "Due"
    ]

    if due_df.empty:
        st.success("No vehicles currently due.")
    else:
        st.dataframe(
            due_df[
                [
                    "vehicle_id",
                    "vehicle_type",
                    "distance_since_service",
                    "days_since_service",
                    "due_reason"
                ]
            ],
            use_container_width=True
        )

    # Data errors
    st.subheader("⚠️ Data Quality Issues")

    error_df = df[
        df["maintenance_status"].isin(
            ["Data Error", "Insufficient Service History"]
        )
    ]

    if error_df.empty:
        st.success("No data errors found.")
    else:
        st.dataframe(
            error_df[
                [
                    "vehicle_id",
                    "maintenance_status"
                ]
            ],
            use_container_width=True
        )

    # Maintenance cost analysis
    st.subheader("💰 Maintenance Cost by Vehicle Type")

    cost_summary = (
        df.groupby("vehicle_type")["cost"]
        .sum()
    )

    st.bar_chart(cost_summary)

    st.write("Total maintenance cost: ₹",
             f"{df['cost'].sum():,.0f}")

except Exception as e:
    st.error(f"Unable to process the CSV: {e}")
