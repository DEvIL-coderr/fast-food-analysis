# Fast Food Nutrition Data Science Analysis

This repository contains the fast-food nutritional analysis for the Data Science Lab assignment.

## Dataset input
- `data/raw/fastfood_dataset.csv`: restaurant menu items and nutrition fields.

## Run the analysis (Windows)
```cmd
py -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python run_fastfood.py
```
You can also double-click `run_fastfood.bat` after installing the dependencies.

## Questions covered
1. Restaurant with the most distinct menu items.
2. Top 10 items by calories.
3. Average calories by restaurant.
4. Average protein by restaurant.
5. Highest and lowest average total fat.
6. Highest-sugar items and their calories.
7. Salad versus Other nutritional comparison.
8. Low-calorie/high-protein restaurant score.
9. Ten highest items by custom Health Risk Score.
10. Overall restaurant menu health ranking.

## Outputs
- `results/fastfood/`: question-wise CSV tables.
- `results/figures/`: charts for this section.

## Methodology notes
The low-calorie/high-protein score equally weights the two percentile components. The Health Risk Score uses calories (20%), total fat (20%), saturated fat (20%), trans fat (15%), cholesterol (10%), and sodium (15%). The overall menu score equally combines nine normalized nutrient components. These are educational, dataset-relative indices, not clinical or regulatory ratings. The current source `salad` field contains only `Other`, so a real Salad-versus-Other comparison cannot be calculated.
