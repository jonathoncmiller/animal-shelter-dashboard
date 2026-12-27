"""Runnable portfolio companion to the original shelter dashboard notebook.

The default records are fictional. Set MONGODB_URI to use a database you own.
"""
from collections import Counter
import os
from typing import Any

from dash import Dash, Input, Output, dash_table, dcc, html
import plotly.graph_objects as go
from pymongo import MongoClient

DEMO = [
    {"name": "Maple", "animal_type": "Dog", "breed": "Labrador Retriever", "outcome_type": "Adoption", "location_lat": 30.29, "location_long": -97.74},
    {"name": "Fern", "animal_type": "Dog", "breed": "German Shepherd", "outcome_type": "Transfer", "location_lat": 30.31, "location_long": -97.70},
    {"name": "Clover", "animal_type": "Dog", "breed": "Golden Retriever", "outcome_type": "Adoption", "location_lat": 30.25, "location_long": -97.78},
    {"name": "Juniper", "animal_type": "Cat", "breed": "Domestic Shorthair", "outcome_type": "Adoption", "location_lat": 30.27, "location_long": -97.72},
    {"name": "Poppy", "animal_type": "Cat", "breed": "Domestic Medium Hair", "outcome_type": "Return to Owner", "location_lat": 30.33, "location_long": -97.76},
    {"name": "Moss", "animal_type": "Dog", "breed": "Mixed Breed", "outcome_type": "Transfer", "location_lat": 30.23, "location_long": -97.71},
    {"name": "Basil", "animal_type": "Dog", "breed": "Labrador Retriever", "outcome_type": "Return to Owner", "location_lat": 30.28, "location_long": -97.79},
]
FIELDS = ("name", "animal_type", "breed", "outcome_type", "location_lat", "location_long")
TABLE_FIELDS = FIELDS[:4]


def load_records() -> tuple[list[dict[str, Any]], str]:
    uri = os.getenv("MONGODB_URI")
    if not uri:
        return [dict(row) for row in DEMO], "Synthetic demo data"
    database = os.getenv("MONGODB_DB", "aac")
    collection = os.getenv("MONGODB_COLLECTION", "animals")
    projection = {field: 1 for field in FIELDS}
    projection["_id"] = 0
    with MongoClient(uri, serverSelectionTimeoutMS=5000) as client:
        records = list(client[database][collection].find({}, projection).limit(2000))
    return [{key: row.get(key) for key in FIELDS} for row in records], "MongoDB records (up to 2,000)"


def filter_records(records: list[dict[str, Any]], animal: str, query: str | None) -> list[dict[str, Any]]:
    needle = (query or "").strip().casefold()
    return [row for row in records
            if (animal == "All" or row.get("animal_type") == animal)
            and needle in str(row.get("breed") or "").casefold()]


def coordinates(row: dict[str, Any]) -> tuple[float, float] | None:
    try:
        lat, lon = float(row["location_lat"]), float(row["location_long"])
    except (KeyError, TypeError, ValueError):
        return None
    return (lat, lon) if -90 <= lat <= 90 and -180 <= lon <= 180 else None


def figures(rows: list[dict[str, Any]]) -> tuple[go.Figure, go.Figure]:
    counts = Counter(str(row.get("breed") or "Unknown") for row in rows)
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:12]
    chart = go.Figure(go.Bar(x=[item[1] for item in reversed(ordered)],
                             y=[item[0] for item in reversed(ordered)],
                             orientation="h", marker_color="#087f8c"))
    chart.update_layout(title="Records by breed (top 12)", xaxis_title="Animals", margin=dict(l=20, r=20, t=55, b=30), template="plotly_white")
    valid = [(row, point) for row in rows if (point := coordinates(row)) is not None]
    geo = go.Figure(go.Scattergeo(lat=[p[0] for _, p in valid], lon=[p[1] for _, p in valid],
                                 text=[str(r.get("name") or "Unnamed") for r, _ in valid],
                                 mode="markers", marker=dict(size=10, color="#087f8c")))
    geo.update_geos(scope="usa", fitbounds="locations" if valid else False, showland=True, landcolor="#edf3ed")
    geo.update_layout(title="Record locations", margin=dict(l=10, r=10, t=55, b=10), template="plotly_white")
    return chart, geo


def create_app() -> Dash:
    records, mode = load_records()
    types = sorted({str(row["animal_type"]) for row in records if row.get("animal_type")})
    app = Dash(__name__, title="Animal Shelter Dashboard")
    app.layout = html.Main([
        html.H1("Animal Shelter Dashboard"),
        html.P(mode + " | Portfolio demo; not an operational rescue recommendation tool."),
        html.Div([
            html.Div([html.Label("Animal type"), dcc.Dropdown(["All", *types], "All", id="animal-type", clearable=False)], style={"minWidth": "180px", "flex": "1"}),
            html.Div([html.Label("Breed search"), dcc.Input(id="breed-filter", type="search", debounce=True, placeholder="Search breed", style={"width": "100%", "padding": "10px"})], style={"minWidth": "180px", "flex": "1"}),
        ], style={"display": "flex", "gap": "20px", "flexWrap": "wrap"}),
        html.H2(id="record-count"),
        dash_table.DataTable(id="records", columns=[{"name": field.replace("_", " ").title(), "id": field} for field in TABLE_FIELDS], page_size=10, sort_action="native", style_table={"overflowX": "auto"}, style_cell={"textAlign": "left", "padding": "12px"}, style_header={"backgroundColor": "#e8f2f4", "fontWeight": "bold"}),
        html.Div([dcc.Graph(id="breed-chart", style={"flex": "1", "minWidth": "300px"}),
                  dcc.Graph(id="shelter-map", style={"flex": "1", "minWidth": "300px"})], style={"display": "flex", "flexWrap": "wrap"}),
    ], style={"maxWidth": "1100px", "margin": "32px auto", "padding": "20px", "fontFamily": "system-ui, sans-serif", "color": "#16333a"})

    @app.callback(Output("records", "data"), Output("record-count", "children"),
                  Output("breed-chart", "figure"), Output("shelter-map", "figure"),
                  Input("animal-type", "value"), Input("breed-filter", "value"))
    def update(animal: str, query: str | None):
        rows = filter_records(records, animal, query)
        chart, geo = figures(rows)
        table = [{field: row.get(field) for field in TABLE_FIELDS} for row in rows]
        return table, f"{len(rows):,} matching records", chart, geo

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", debug=False)
