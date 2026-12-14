# End-to-End Country Data Pipeline & Analytics System

This project scrapes the first 20 country records from <https://www.scrapethissite.com/pages/simple/>, stores them in SQLite, exposes CRUD endpoints through FastAPI, and uses a client to export CSV data and create a scatter plot.

## Files

- `scraper.py` — downloads and parses the webpage, then inserts/refreshes the first 20 records in SQLite.
- `country_database.py` — OOP database manager with Create, Read, Update, Delete, and an upsert helper.
- `main.py` — FastAPI REST API.
- `client.py` — retrieves the API data, prints a Pandas DataFrame, exports CSV, and creates a Matplotlib scatter plot.
- `requirements.txt` — Python dependencies.

## Windows setup (VS Code terminal)

Use Python **3.10 or newer**. Open this folder in VS Code, then open **Terminal → New Terminal**.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation, run this for the current terminal session and try activation again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

For Command Prompt instead of PowerShell, activate with:

```bat
.venv\Scripts\activate.bat
```

## Run the pipeline

1. Scrape and populate the database:

   ```powershell
   python scraper.py
   ```

2. Start the API (keep this terminal open):

   ```powershell
   python -m uvicorn main:app --reload
   ```

3. Open the interactive API documentation at <http://127.0.0.1:8000/docs>.

4. Open a **second** VS Code terminal, activate `.venv` there too, and run the client:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   python client.py
   ```

The client creates `exported_countries.csv` and `population_vs_area.png` in this project folder.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/countries` | Get all countries |
| GET | `/countries/{country_name}` | Get one country by name |
| POST | `/countries` | Create a country |
| PUT | `/countries/{country_name}` | Update a country's capital, population, and area |
| DELETE | `/countries/{country_name}` | Delete a country |

### Example POST JSON

```json
{
  "country_name": "Exampleland",
  "capital": "Example City",
  "population": 123456,
  "area": 789.5
}
```

### Example PUT JSON

```json
{
  "capital": "New Example City",
  "population": 123999,
  "area": 790.0
}
```

Country name is the primary key and is not changed by the PUT endpoint. To change a name, delete the old record and create a new one.

## Notes

- SQLite's `countries.db` file and the table are created automatically.
- Re-running `scraper.py` refreshes existing scraped records without creating duplicates.
- The scraper preserves the order shown on the source page and takes only the first 20 complete records.
- The API and client use `127.0.0.1:8000` by default. Keep the API running while using `client.py`.
