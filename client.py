"""Fetch country data from the API, export CSV, and create a scatter plot."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import requests

API_URL = "http://127.0.0.1:8000/countries"
OUTPUT_DIRECTORY = Path(__file__).resolve().parent
CSV_PATH = OUTPUT_DIRECTORY / "exported_countries.csv"
PLOT_PATH = OUTPUT_DIRECTORY / "population_vs_area.png"


def main() -> None:
    try:
        response = requests.get(API_URL, timeout=15)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise SystemExit(
            "Could not connect to the Country Data API. "
            "Start the API first with: python -m uvicorn main:app --reload\n"
            f"Details: {exc}"
        ) from exc

    countries = response.json()
    if not countries:
        raise SystemExit("The API returned no countries. Run scraper.py first.")

    dataframe = pd.DataFrame(countries)
    expected_columns = ["country_name", "capital", "population", "area"]
    dataframe = dataframe[expected_columns]

    print("\nCountry data received from the API:\n")
    print(dataframe.to_string(index=False))

    # utf-8-sig helps Excel display accented country names correctly on Windows.
    dataframe.to_csv(CSV_PATH, index=False, encoding="utf-8-sig")
    print(f"\nCSV exported successfully: {CSV_PATH}")

    plt.figure(figsize=(10, 6))
    plt.scatter(dataframe["population"], dataframe["area"], alpha=0.75)
    plt.title("Population vs. Area of the First 20 Countries")
    plt.xlabel("Population")
    plt.ylabel("Area (sq. km)")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.tight_layout()
    plt.savefig(PLOT_PATH, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Scatter plot saved successfully: {PLOT_PATH}")


if __name__ == "__main__":
    main()
