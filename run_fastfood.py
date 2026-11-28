"""Run only Section 3: Fast Food Nutrition analysis."""
from src.fastfood_analysis import run_fastfood_analysis
from src.section_runner import run_section


if __name__ == "__main__":
    raise SystemExit(run_section(
        "SECTION 3 - FAST FOOD DATASET",
        "fastfood",
        "fastfood_",
        run_fastfood_analysis,
    ))
