# inference.py
import pandas as pd


# ===============================
# Load dataset
# ===============================
df = pd.read_csv("places_enriched.csv")
df = df.fillna("")


# ===============================
# HARD FILTERS (REJECTION RULES)
# ===============================
def reject_place(row, user):
    season = user.get("season", "").lower()
    travel_type = user.get("travel_type", "").lower()
    budget = user.get("budget", "").lower()

    category = row["Category"].lower()
    region = row["Region"].lower()
    accessibility = row["Accessibility"].lower()

    # Family + difficult = reject
    if travel_type == "family" and accessibility == "difficult":
        return True

    # Budget + luxury-ish places
    if budget == "budget" and category in ["beach"] and region in ["island"]:
        return True

    # Summer + desert / west India
    if season == "summer" and region in ["west", "central"]:
        return True

    return False


# ===============================
# SCORING FUNCTIONS
# ===============================
def category_score(category, interest):
    category = category.lower()
    interest = interest.lower()

    if interest in category:
        return 1.0

    soft = {
        "nature": ["adventure", "beach"],
        "adventure": ["nature"],
        "heritage": ["culture"],
        "spiritual": ["religious", "heritage"],
        "culture": ["heritage"]
    }

    if interest in soft and category in soft[interest]:
        return 0.7

    return 0.3


def travel_type_score(travel_type, category):
    travel_type = travel_type.lower()
    category = category.lower()

    matrix = {
        "family": {"heritage": 1.0, "religious": 1.0, "nature": 0.8},
        "solo": {"adventure": 1.0, "spiritual": 1.0, "nature": 0.8},
        "couple": {"beach": 1.0, "nature": 0.9, "heritage": 0.8},
        "friends": {"adventure": 1.0, "beach": 1.0}
    }

    return matrix.get(travel_type, {}).get(category, 0.5)


def accessibility_score(level):
    if level.lower() == "easy":
        return 1.0
    if level.lower() == "moderate":
        return 0.7
    return 0.4


def budget_score(budget, category):
    budget = budget.lower()
    category = category.lower()

    if budget == "budget":
        return 1.0 if category in ["heritage", "religious", "nature"] else 0.4

    if budget == "mid":
        return 0.8

    if budget == "luxury":
        return 1.0 if category in ["beach", "heritage", "nature"] else 0.6

    return 0.6


def season_score(season, region):
    season = season.lower()
    region = region.lower()

    if season == "summer" and region in ["north", "mountain"]:
        return 1.0
    if season == "winter" and region in ["south", "coastal"]:
        return 1.0
    if season == "monsoon" and region in ["north", "mountain"]:
        return 0.5

    return 0.8


# ===============================
# MAIN INFERENCE
# ===============================
def run_inference(user):

    results = []

    for _, row in df.iterrows():

        # HARD REJECT
        if reject_place(row, user):
            continue

        cat = row["Category"]
        region = row["Region"]

        c_score = category_score(cat, user.get("interest", ""))
        t_score = travel_type_score(user.get("travel_type", ""), cat)
        a_score = accessibility_score(row["Accessibility"])
        b_score = budget_score(user.get("budget", ""), cat)
        s_score = season_score(user.get("season", ""), region)

        final_score = (
            0.30 * c_score +
            0.25 * t_score +
            0.15 * a_score +
            0.15 * b_score +
            0.15 * s_score
        )

        results.append({
            "name": row["Destination Name"],
            "description": f"{row['Popular Attraction']} · {row['State']}",
            "region": region,
            "category": cat,
            "raw_score": final_score
        })

    df_res = pd.DataFrame(results)

    # ===============================
    # DIVERSITY CONTROL
    # ===============================
    final_rows = []
    used_regions = set()
    used_categories = set()

    for _, r in df_res.sort_values("raw_score", ascending=False).iterrows():
        if r["region"] in used_regions and r["category"] in used_categories:
            continue

        final_rows.append(r)
        used_regions.add(r["region"])
        used_categories.add(r["category"])

        if len(final_rows) == 5:
            break

    final_df = pd.DataFrame(final_rows)

    # ===============================
    # NORMALIZE TO REALISTIC %
    # ===============================
    min_s = final_df["raw_score"].min()
    max_s = final_df["raw_score"].max()

    def normalize(x):
        if max_s == min_s:
            return 85.0
        return round(65 + ((x - min_s) / (max_s - min_s)) * 30, 1)

    final_df["match_percentage"] = final_df["raw_score"].apply(normalize)

    return {
        "recommendations": final_df[[
            "name",
            "description",
            "match_percentage"
        ]].to_dict(orient="records"),
        "explanation": (
            "Recommendations are generated using hard travel constraints, "
            "user-context scoring, budget sensitivity, seasonal suitability "
            "and diversity balancing."
        )
    }
