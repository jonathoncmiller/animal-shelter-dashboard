# Animal Shelter Dashboard

A Python dashboard for looking through animal shelter records. You can filter by animal type, search by breed, and see the results in a table, a bar chart and a map.

This started as a notebook for my CS-340 class at SNHU. `dashboard.py` was added later so the project can run without the class database.

## Run it

You need Python 3.10 or newer.

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python dashboard.py
```

Then open http://127.0.0.1:8050.

It uses a few made-up records by default, so you don't need a database.

## Use your own MongoDB data

Set these environment variables before starting it:

| Variable | Default | What it is |
| --- | --- | --- |
| `MONGODB_URI` | none | Your connection string |
| `MONGODB_DB` | `aac` | Database name |
| `MONGODB_COLLECTION` | `animals` | Collection name |

It loads up to 2,000 records and only reads from the database. Don't commit your connection string.

## Tests

```bash
python -m unittest -v
```

The tests cover the sample data, filters, map coordinates, empty results and page layout. They also run on GitHub with each push.

## Files

- `dashboard.py`: the dashboard
- `test_dashboard.py`: the tests
- `ProjectTwoDashboard.ipynb`: my original class notebook. It won't run by itself because the class dataset, database module and image aren't included.
