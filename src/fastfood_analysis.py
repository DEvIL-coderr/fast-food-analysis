from __future__ import annotations

import pandas as pd
import numpy as np
from .common import ROOT, numeric, save_table, plot_bar, minmax, percentile

NUMERIC_COLS = ["calories", "cal_fat", "total_fat", "sat_fat", "trans_fat", "cholesterol", "sodium", "total_carb", "fiber", "sugar", "protein", "vit_a", "vit_c", "calcium"]


def run_fastfood_analysis() -> tuple[dict[str, pd.DataFrame], list[str]]:
    path = ROOT / "data" / "raw" / "fastfood_dataset.csv"
    if not path.exists():
        raise FileNotFoundError("Fast-food section needs fastfood_dataset.csv in data/raw.")
    df = pd.read_csv(path)
    df.columns = df.columns.str.strip().str.lower()
    df = numeric(df, NUMERIC_COLS)
    df = df.dropna(subset=["restaurant", "item"]).copy()
    df["restaurant"] = df["restaurant"].astype(str).str.strip()
    df["item"] = df["item"].astype(str).str.strip()
    results: dict[str, pd.DataFrame] = {}

    # Q1: menu sizes.
    menu_counts = df.groupby("restaurant", as_index=False).agg(food_item_count=("item", "nunique")).sort_values("food_item_count", ascending=False)
    results["Q1 Restaurants with most menu items"] = save_table(menu_counts, "fastfood", "q01_restaurant_menu_counts.csv")

    # Q2: highest calories.
    calories = df.dropna(subset=["calories"]).sort_values("calories", ascending=False)
    results["Q2 Top 10 highest-calorie food items"] = save_table(calories[["restaurant", "item", "calories"]].head(10), "fastfood", "q02_top10_calories.csv")
    plot_bar(calories[["item", "calories"]], "item", "calories", "Top 10 highest-calorie menu items", "fastfood_top_calories.png", top_n=10)

    # Q3: mean calories per restaurant.
    avg_cal = df.groupby("restaurant", as_index=False).agg(average_calories=("calories", "mean"), items=("item", "nunique")).sort_values("average_calories", ascending=False)
    results["Q3 Average calories by restaurant"] = save_table(avg_cal, "fastfood", "q03_average_calories_by_restaurant.csv")

    # Q4: mean protein.
    protein = df.groupby("restaurant", as_index=False).agg(average_protein=("protein", "mean"), items=("item", "nunique")).sort_values("average_protein", ascending=False)
    results["Q4 Average protein by restaurant"] = save_table(protein, "fastfood", "q04_average_protein_by_restaurant.csv")

    # Q5: average total fat ascending/descending.
    fat = df.groupby("restaurant", as_index=False).agg(average_total_fat=("total_fat", "mean"), items=("item", "nunique")).sort_values("average_total_fat", ascending=False)
    results["Q5 Average total fat by restaurant"] = save_table(fat, "fastfood", "q05_average_total_fat_by_restaurant.csv")

    # Q6: sugar extremes and calories.
    sugar = df.dropna(subset=["sugar"]).sort_values("sugar", ascending=False)
    results["Q6 Food items with highest sugar"] = save_table(sugar[["restaurant", "item", "sugar", "calories"]].head(10), "fastfood", "q06_top_sugar_items.csv")

    # Q7: salad versus other. Preserve available categories and report if only one exists.
    salad = df.groupby("salad", dropna=False, as_index=False).agg(
        item_count=("item", "nunique"), average_calories=("calories", "mean"), average_total_fat=("total_fat", "mean"),
        average_carbs=("total_carb", "mean"), average_protein=("protein", "mean")
    ).sort_values("item_count", ascending=False)
    results["Q7 Salad versus other nutritional comparison"] = save_table(salad, "fastfood", "q07_salad_vs_other.csv")

    # Q8: restaurant balance between low calories and high protein.
    combo = df.groupby("restaurant", as_index=False).agg(average_calories=("calories", "mean"), average_protein=("protein", "mean"), items=("item", "nunique"))
    combo["low_calorie_score"] = percentile(combo["average_calories"], higher_is_better=False) * 100
    combo["protein_score"] = percentile(combo["average_protein"], higher_is_better=True) * 100
    combo["low_calorie_high_protein_score"] = 0.5 * combo["low_calorie_score"] + 0.5 * combo["protein_score"]
    combo = combo.sort_values("low_calorie_high_protein_score", ascending=False)
    results["Q8 Best low-calorie high-protein restaurant"] = save_table(combo, "fastfood", "q08_low_calorie_high_protein_restaurants.csv")

    # Q9: Health Risk Score. Median-impute numeric risk fields to keep rows; normalize to 0-100.
    risk_fields = ["calories", "total_fat", "sat_fat", "trans_fat", "cholesterol", "sodium"]
    risk = df.copy()
    for col in risk_fields:
        risk[col] = risk[col].fillna(risk[col].median())
    weights = {"calories": 0.20, "total_fat": 0.20, "sat_fat": 0.20, "trans_fat": 0.15, "cholesterol": 0.10, "sodium": 0.15}
    risk["health_risk_score"] = 0.0
    for col, weight in weights.items():
        risk[col + "_risk_component"] = minmax(risk[col]) * 100
        risk["health_risk_score"] += risk[col + "_risk_component"] * weight
    risk = risk.sort_values("health_risk_score", ascending=False)
    risk_cols = ["restaurant", "item", *risk_fields, "health_risk_score"]
    results["Q9 Ten least healthy items by Health Risk Score"] = save_table(risk[risk_cols].head(10), "fastfood", "q09_health_risk_top10.csv")
    plot_bar(risk[["item", "health_risk_score"]], "item", "health_risk_score", "Highest Health Risk Score food items", "fastfood_health_risk_top10.png", top_n=10)

    # Q10: healthy menu score - lower calories/fat/sugar/sodium and higher fibre/protein/vitamins.
    positive = ["fiber", "protein", "vit_a", "vit_c", "calcium"]
    negative = ["calories", "total_fat", "sugar", "sodium"]
    food = df.copy()
    for col in positive + negative:
        food[col] = food[col].fillna(food[col].median())
    for col in negative:
        food[col + "_health_component"] = minmax(food[col], higher_is_better=False) * 100
    for col in positive:
        food[col + "_health_component"] = minmax(food[col], higher_is_better=True) * 100
    component_cols = [c + "_health_component" for c in negative + positive]
    food["item_health_score"] = food[component_cols].mean(axis=1)
    healthy = food.groupby("restaurant", as_index=False).agg(
        average_health_score=("item_health_score", "mean"), items=("item", "nunique"),
        average_calories=("calories", "mean"), average_total_fat=("total_fat", "mean"),
        average_sugar=("sugar", "mean"), average_sodium=("sodium", "mean"), average_fiber=("fiber", "mean"),
        average_protein=("protein", "mean"), average_vit_a=("vit_a", "mean"), average_vit_c=("vit_c", "mean"), average_calcium=("calcium", "mean")
    ).sort_values("average_health_score", ascending=False)
    results["Q10 Restaurant health ranking"] = save_table(healthy, "fastfood", "q10_restaurant_health_ranking.csv")

    plot_bar(avg_cal, "restaurant", "average_calories", "Average calories by restaurant", "fastfood_avg_calories_by_restaurant.png", top_n=15)
    plot_bar(healthy, "restaurant", "average_health_score", "Restaurant menu health score", "fastfood_restaurant_health_score.png", top_n=15)

    categories = sorted([str(x) for x in df["salad"].dropna().unique()])
    notes = [
        "The Health Risk Score is an educational, dataset-relative index (0-100) using min-max normalized calories 20%, total fat 20%, saturated fat 20%, trans fat 15%, cholesterol 10%, and sodium 15%. A higher score means higher relative risk within this dataset; it is not a medical standard.",
        "The overall restaurant health score equally averages nine min-max components: lower calories, total fat, sugar and sodium; higher fibre, protein, vitamin A, vitamin C and calcium. Missing nutrient values used in scoring are median-imputed across the dataset.",
        "Restaurant rankings are based on average menu-item metrics, not sales, serving sizes, or how often customers order an item.",
        f"Available values in the source 'salad' field: {categories if categories else 'none'}. If only one category is present, Q7 cannot establish a salad-versus-other comparison from this file.",
    ]
    return results, notes
