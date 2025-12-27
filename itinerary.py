# itinerary.py
import pandas as pd


# ===============================
# Load enriched places dataset
# ===============================
df = pd.read_csv("places_enriched.csv")
df = df.fillna("")


# ===============================
# Helper: build day plan text
# ===============================
def build_day_plan(day, places, category):
    if category.lower() == "adventure":
        prefix = "Adventure activities and sightseeing at"
    elif category.lower() == "nature":
        prefix = "Nature exploration at"
    elif category.lower() == "beach":
        prefix = "Relax and enjoy beach experiences at"
    elif category.lower() == "religious":
        prefix = "Spiritual visits to"
    else:
        prefix = "Sightseeing at"

    return f"{prefix} {', '.join(places)}."


# ===============================
# Generate Itinerary
# ===============================
def generate_itinerary(place, days, members, ages):
    """
    Generates a realistic day-wise itinerary
    using famous places of the destination
    """

    # Find destination row
    row = df[df["Destination Name"].str.lower() == place.lower()]

    if row.empty:
        return {
            "place": place,
            "itinerary": [{
                "day": 1,
                "plan": "Arrival, hotel check-in and local exploration."
            }]
        }

    row = row.iloc[0]

    famous_places = [p.strip() for p in row["Famous Places"].split(",")]
    category = row["Category"]
    state = row["State"]

    itinerary = []
    total_places = len(famous_places)

    # Places per day logic
    per_day = max(1, total_places // days)

    index = 0
    for day in range(1, days + 1):

        if day == 1:
            plan = (
                f"Arrival at {place}, {state}. "
                f"Hotel check-in and evening walk. "
                f"Visit {famous_places[0]}."
            )
            index = 1

        elif day == days:
            remaining = famous_places[index:]
            if remaining:
                plan = build_day_plan(day, remaining, category)
            else:
                plan = "Shopping, leisure time and departure preparation."

        else:
            day_places = famous_places[index:index + per_day]
            index += per_day

            if not day_places:
                plan = "Leisure day to relax and explore local markets."
            else:
                plan = build_day_plan(day, day_places, category)

        itinerary.append({
            "day": day,
            "plan": plan
        })

    return {
        "place": place,
        "members": members,
        "ages": ages,
        "itinerary": itinerary
    }
