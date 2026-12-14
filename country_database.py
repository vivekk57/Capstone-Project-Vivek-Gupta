"""SQLite database layer for country records."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


class CountryDatabaseManager:
    """Create and manage country records in an SQLite database.

    Country name is the natural primary key, so each country name must be unique.
    """

    def __init__(self, db_path: str | Path | None = None) -> None:
        if db_path is None:
            db_path = Path(__file__).resolve().parent / "countries.db"
        self.db_path = Path(db_path).resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.create_table()

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    def create_table(self) -> None:
        """Create the countries table if it does not already exist."""
        with self._connection() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS countries (
                    country_name TEXT PRIMARY KEY,
                    capital TEXT NOT NULL,
                    population INTEGER NOT NULL CHECK (population >= 0),
                    area REAL NOT NULL CHECK (area >= 0)
                )
                """
            )

    @staticmethod
    def _row_to_dict(row: sqlite3.Row | None) -> dict | None:
        return dict(row) if row is not None else None

    def create_country(
        self, country_name: str, capital: str, population: int, area: float
    ) -> dict:
        """Insert a new country. Raises IntegrityError if the name already exists."""
        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO countries (country_name, capital, population, area)
                VALUES (?, ?, ?, ?)
                """,
                (country_name, capital, population, area),
            )
        return self.get_country(country_name)  # type: ignore[return-value]

    def upsert_country(self, country: dict) -> None:
        """Insert a country, or refresh its details if it already exists."""
        with self._connection() as connection:
            connection.execute(
                """
                INSERT INTO countries (country_name, capital, population, area)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(country_name) DO UPDATE SET
                    capital = excluded.capital,
                    population = excluded.population,
                    area = excluded.area
                """,
                (
                    country["country_name"],
                    country["capital"],
                    country["population"],
                    country["area"],
                ),
            )

    def get_all_countries(self) -> list[dict]:
        """Return all countries in insertion order."""
        with self._connection() as connection:
            rows = connection.execute(
                """
                SELECT country_name, capital, population, area
                FROM countries
                ORDER BY rowid
                """
            ).fetchall()
        return [dict(row) for row in rows]

    def get_country(self, country_name: str) -> dict | None:
        """Return one country by its primary key, or None if not found."""
        with self._connection() as connection:
            row = connection.execute(
                """
                SELECT country_name, capital, population, area
                FROM countries
                WHERE country_name = ?
                """,
                (country_name,),
            ).fetchone()
        return self._row_to_dict(row)

    def update_country(
        self, country_name: str, capital: str, population: int, area: float
    ) -> dict | None:
        """Update an existing country. Return None if it does not exist."""
        with self._connection() as connection:
            cursor = connection.execute(
                """
                UPDATE countries
                SET capital = ?, population = ?, area = ?
                WHERE country_name = ?
                """,
                (capital, population, area, country_name),
            )
            if cursor.rowcount == 0:
                return None

        return self.get_country(country_name)

    def delete_country(self, country_name: str) -> bool:
        """Delete a country by name. Return True if a row was deleted."""
        with self._connection() as connection:
            cursor = connection.execute(
                "DELETE FROM countries WHERE country_name = ?",
                (country_name,),
            )
        return cursor.rowcount > 0
