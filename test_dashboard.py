import os
import unittest
from unittest.mock import patch

from dashboard import DEMO, coordinates, create_app, filter_records, figures, load_records


class DashboardTests(unittest.TestCase):
    def test_demo_is_available_without_database(self):
        with patch.dict(os.environ, {}, clear=True):
            records, mode = load_records()
        self.assertEqual(mode, "Synthetic demo data")
        self.assertEqual(len(records), len(DEMO))
        self.assertIsNot(records[0], DEMO[0])

    def test_filter_type_and_case_insensitive_breed(self):
        rows = filter_records(DEMO, "Dog", " LABRADOR ")
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(r["animal_type"] == "Dog" for r in rows))
        self.assertEqual(filter_records(DEMO, "Cat", "labrador"), [])
        self.assertEqual(filter_records(DEMO, "All", None), DEMO)

    def test_coordinates_validate_bounds(self):
        self.assertIsNotNone(coordinates(DEMO[0]))
        self.assertIsNone(coordinates({"location_lat": 91, "location_long": 0}))
        self.assertIsNone(coordinates({}))
        self.assertIsNone(coordinates({"location_lat": "unknown", "location_long": 0}))

    def test_figures_support_empty_results(self):
        chart, geo = figures([])
        self.assertEqual(len(chart.data[0].x), 0)
        self.assertEqual(len(geo.data[0].lat), 0)

    def test_demo_application_layout(self):
        with patch.dict(os.environ, {}, clear=True):
            app = create_app()
        client = app.server.test_client()
        self.assertEqual(client.get("/").status_code, 200)
        self.assertEqual(client.get("/_dash-layout").status_code, 200)
        self.assertEqual(client.get("/_dash-dependencies").status_code, 200)


if __name__ == "__main__":
    unittest.main()
