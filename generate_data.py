
import csv
import random
import os
from datetime import date, timedelta

os.makedirs("data", exist_ok=True)

today = date.today()

vehicle_types = ["Bus", "Van", "Car"]
service_types = ["Oil change", "Brake", "Tyre", "General"]

records = []

for i in range(1, 121):

    vehicle_id = f"VEH{i:03d}"
    vehicle_type = random.choice(vehicle_types)

    current_km = random.randint(10000, 150000)
    odometer_km = current_km - random.randint(1000, 15000)

    service_date = today - timedelta(
        days=random.randint(1, 300)
    )

    # Special test case: No service history
    if i == 119:
        service_date = ""
        odometer_km = ""

    # Special test case: Invalid odometer reading
    if i == 120:
        odometer_km = current_km + 5000

    records.append({
        "vehicle_id": vehicle_id,
        "vehicle_type": vehicle_type,
        "service_date": service_date,
        "odometer_km": odometer_km,
        "current_km": current_km,
        "service_type": random.choice(service_types),
        "cost": random.randint(1500, 12000)
    })

with open(
    "data/fleet_service.csv",
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "vehicle_id",
            "vehicle_type",
            "service_date",
            "odometer_km",
            "current_km",
            "service_type",
            "cost"
        ]
    )

    writer.writeheader()
    writer.writerows(records)

print("Successfully generated 120 vehicle records!")
