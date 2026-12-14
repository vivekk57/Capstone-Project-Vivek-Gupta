"""Scrape the first 20 country records and save them to SQLite."""

import re
import requests
from bs4 import BeautifulSoup

from country_database import CountryDatabaseManager

URL = "https://www.scrapethissite.com/pages/simple/"
COUNTRY_LIMIT = 20


def scrape_countries(limit: int = COUNTRY_LIMIT) -> list[dict]:
    """Return up to `limit` countries in the order shown on the webpage."""
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; CountryDataPipeline/1.0)"
    }

    try:
        response = requests.get(URL, headers=headers, timeout=20)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise RuntimeError(f"Could not download the country page: {exc}") from exc

    soup = BeautifulSoup(response.text, "html.parser")
    country_blocks = soup.select("div.country")

    if not country_blocks:
        raise RuntimeError(
            "No country records were found. The website's HTML structure may have changed."
        )

    countries = []
    for block in country_blocks[:limit]:
        name_element = block.select_one(".country-name")
        capital_element = block.select_one(".country-capital")
        population_element = block.select_one(".country-population")
        area_element = block.select_one(".country-area")

        if not all((name_element, capital_element, population_element, area_element)):
            # Skip incomplete blocks rather than storing partial records.
            continue

        country_name = name_element.get_text(strip=True)
        capital = capital_element.get_text(strip=True)
        population_text = population_element.get_text(strip=True)
        area_text = area_element.get_text(strip=True)

        # Remove thousands separators or other non-numeric characters if present.
        population_digits = re.sub(r"[^0-9]", "", population_text)
        if not population_digits:
            raise ValueError(f"Invalid population for {country_name}: {population_text!r}")

        try:
            population = int(population_digits)
            area = float(area_text.replace(",", ""))
        except ValueError as exc:
            raise ValueError(
                f"Could not convert numeric data for {country_name}: "
                f"population={population_text!r}, area={area_text!r}"
            ) from exc

        countries.append(
            {
                "country_name": country_name,
                "capital": capital,
                "population": population,
                "area": area,
            }
        )

    if len(countries) != min(limit, len(country_blocks)):
        raise RuntimeError(
            f"Expected {min(limit, len(country_blocks))} complete records, "
            f"but scraped {len(countries)}. Check the website's HTML structure."
        )

    return countries


def main() -> None:
    countries = scrape_countries(COUNTRY_LIMIT)
    database = CountryDatabaseManager()

    # Upsert makes this script safe to run repeatedly.
    for country in countries:
        database.upsert_country(country)

    print(f"Successfully scraped and saved {len(countries)} countries.")
    for country in countries:
        print(
            f"{country['country_name']}: {country['capital']}, "
            f"population={country['population']:,}, area={country['area']:,.1f} km²"
        )
    print(f"\nDatabase file: {database.db_path}")


if __name__ == "__main__":
    main()
