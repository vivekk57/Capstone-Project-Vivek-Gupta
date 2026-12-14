"""FastAPI application exposing the country database."""

import sqlite3
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

from country_database import CountryDatabaseManager

app = FastAPI(
    title="Country Data API",
    description="CRUD API for the first 20 countries scraped from Scrape This Site.",
    version="1.0.0",
)

database = CountryDatabaseManager()


class CountryCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    country_name: str = Field(min_length=1, description="Unique country name")
    capital: str = Field(min_length=1)
    population: int = Field(ge=0)
    area: float = Field(ge=0, description="Area in square kilometres")


class CountryUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    capital: str = Field(min_length=1)
    population: int = Field(ge=0)
    area: float = Field(ge=0, description="Area in square kilometres")


@app.get("/", tags=["Health"])
def home():
    return {"message": "Country Data API is running", "docs": "/docs"}


@app.get("/countries", tags=["Countries"])
def get_countries():
    """Retrieve all stored country records."""
    return database.get_all_countries()


@app.get("/countries/{country_name}", tags=["Countries"])
def get_country(country_name: str):
    """Retrieve a single country by its name."""
    country = database.get_country(country_name)
    if country is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Country '{country_name}' was not found.",
        )
    return country


@app.post("/countries", status_code=status.HTTP_201_CREATED, tags=["Countries"])
def create_country(country: CountryCreate):
    """Create a new country record."""
    country_data = country.model_dump()
    country_data["country_name"] = country_data["country_name"].strip()
    country_data["capital"] = country_data["capital"].strip()

    if not country_data["country_name"] or not country_data["capital"]:
        raise HTTPException(status_code=422, detail="Country name and capital cannot be blank.")

    try:
        return database.create_country(**country_data)
    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Country '{country_data['country_name']}' already exists.",
        )


@app.put("/countries/{country_name}", tags=["Countries"])
def update_country(country_name: str, country: CountryUpdate):
    """Update an existing country. The primary-key name stays unchanged."""
    updated_country = database.update_country(
        country_name=country_name,
        capital=country.capital.strip(),
        population=country.population,
        area=country.area,
    )
    if updated_country is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Country '{country_name}' was not found.",
        )
    return updated_country


@app.delete("/countries/{country_name}", tags=["Countries"])
def delete_country(country_name: str):
    """Delete a country by its name."""
    deleted = database.delete_country(country_name)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Country '{country_name}' was not found.",
        )
    return {"message": f"Country '{country_name}' was deleted successfully."}
