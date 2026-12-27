# Animal Shelter Explorer

An interactive Python dashboard for exploring animal shelter records using Dash, Plotly, and MongoDB. The original notebook was developed during SNHU CS-340; the standalone companion demonstrates the same data exploration concepts with a modern, reproducible synthetic-data demo.

## What it does

- Browse animal records in a sortable table.
- Filter by animal type and search breeds.
- Visualize breed frequencies and record locations.
- Run immediately with fictional example records, or connect to a MongoDB collection you control.

The demo records and coordinates are synthetic; this tool is illustrative and does not make real-world rescue suitability recommendations.

## Quick start

Requires Python 3.10 or later; CI uses Python 3.12.

```bash
python -m venv .venv
# Activate the virtual environment for your platform
python -m pip install -r requirements.txt
python dashboard.py
```

Open `http://127.0.0.1:8050` in your browser. On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`; on macOS/Linux, use `source .venv/bin/activate`. No database or credentials are required for demo mode.

## Optional MongoDB connection

Set the following environment variables locally, using an account with read-only access to your own data:

| Variable | Default | Purpose |
| --- | --- | --- |
| `MONGODB_URI` | Unset | MongoDB connection string; unset enables synthetic demo |
| `MONGODB_DB` | `aac` | Database name |
| `MONGODB_COLLECTION` | `animals` | Collection name |

The companion reads up to 2,000 records and projects `name`, `animal_type`, `breed`, `outcome_type`, `location_lat`, and `location_long`. It does not modify the database. Never commit connection strings or credentials, and only use records you are permitted to display.

## Architecture

```mermaid
flowchart LR
  Demo[Synthetic records] --> Loader[Record loader]
  Mongo[(MongoDB)] --> Loader
  Loader --> Filter[Filter and coordinate validation]
  Filter --> UI[Dash table and Plotly charts]
```

## Tests

```bash
python -m unittest -v
```

Tests cover standalone data loading, filter behavior, coordinate validation, empty-result figures and the Dash application layout. GitHub Actions runs the test suite when changes are pushed or proposed.

## Repository guide

| File | Purpose |
| --- | --- |
| `dashboard.py` | Standalone, read-only dashboard |
| `requirements.txt` | Python dependencies |
| `test_dashboard.py` | Automated tests |
| `ProjectTwoDashboard.ipynb` | Original academic notebook, preserved for historical context |

The original notebook depended on a separate CRUD module, course dataset and image asset that are not included here. The standalone companion is a later portfolio modernization, documented separately from the original coursework.
