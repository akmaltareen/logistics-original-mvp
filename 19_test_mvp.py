import unittest
import json
import csv

from pathlib import Path
from urllib.request import urlopen, Request
from urllib.error import HTTPError

API_URL = "http://127.0.0.1:8000"

BASE_DIR = Path(__file__).resolve().parent


def get_json(endpoint):

    with urlopen(
        API_URL + endpoint,
        timeout=30
    ) as response:

        return json.load(response)


class TestLogisticsMVP(unittest.TestCase):

    # Test 1: Backend and database
    def test_health(self):

        data = get_json("/health")

        self.assertEqual(data["status"], "ok")
        self.assertEqual(data["database"], "connected")

        request = Request(
            API_URL + "/health",
            headers={
                "Origin": "http://127.0.0.1:5173"
            }
        )

        with urlopen(request, timeout=30) as response:

            self.assertEqual(
                response.headers.get(
                    "Access-Control-Allow-Origin"
                ),
                "http://127.0.0.1:5173"
            )

    # Test 2: Database summary
    def test_summary(self):

        data = get_json("/summary")

        self.assertEqual(data["total_records"], 495863)
        self.assertEqual(data["total_sources"], 5)
        self.assertEqual(data["valid_truck_tracks"], 60861)

    # Test 3: Independent data sources
    def test_data_sources(self):

        expected = {
            "primary": 32065,
            "truck": 101826,
            "cold-chain": 180687,
            "dpf": 766
        }

        for source, count in expected.items():

            with self.subTest(source=source):

                data = get_json(
                    f"/records/source/{source}?limit=2"
                )

                self.assertEqual(
                    data["total_records"], count
                )

                self.assertEqual(
                    len(data["records"]), 2
                )

    # Test 4: DataCo pagination
    def test_pagination(self):

        first = get_json(
            "/records/dataco?limit=2&offset=0"
        )

        second = get_json(
            "/records/dataco?limit=2&offset=2"
        )

        first_ids = {
            row["order_item_id"]
            for row in first["records"]
        }

        second_ids = {
            row["order_item_id"]
            for row in second["records"]
        }

        self.assertEqual(len(first_ids), 2)

        self.assertEqual(len(second_ids), 2)

        self.assertTrue(
            first_ids.isdisjoint(second_ids)
        )

    # Test 5: Verify saved ML predictions
    def test_model_predictions(self):

        prediction_file = (
            BASE_DIR / "data" / "ml" /
            "dataco_test_predictions.csv"
        )

        test_ids = {"167580", "167587"}

        with open(
            prediction_file,
            encoding="utf-8",
            newline=""
        ) as file:

            saved = {
                row["order_item_id"]: row
                for row in csv.DictReader(file)
                if row["order_item_id"] in test_ids
            }

        self.assertEqual(len(saved), 2)

        for item_id, record in saved.items():

            with self.subTest(item_id=item_id):

                data = get_json(
                    f"/predict/dataco/{item_id}"
                )

                self.assertTrue(
                    data["held_out_test_record"]
                )

                self.assertAlmostEqual(
                    data["predicted_delay_probability"],
                    float(
                        record["predicted_delay_probability"]
                    ),
                    delta=0.000051
                )

                self.assertEqual(
                    data["predicted_late_delivery"],
                    int(record["predicted_late_delivery"])
                )

    # Test 6: Evidence-based investigation
    def test_investigation(self):

        data = get_json("/investigate/dataco/5")

        self.assertEqual(
            data["observed_record"]["order_item_id"],
            5
        )

        self.assertEqual(
            data["shipping_deviation_days"], 1
        )

        self.assertEqual(
            data["prediction_assessment"],
            "False Negative"
        )

        self.assertTrue(
            len(data["limitations"]) > 0
        )

    # Test 7: Model evaluation results
    def test_model_performance(self):

        data = get_json("/model/performance")

        self.assertEqual(
            data["selected_model"],
            "Decision Tree"
        )

        self.assertEqual(
            data["test_metrics"]["test_records"],
            12379
        )

        self.assertAlmostEqual(
            data["test_metrics"]["accuracy"],
            0.724937,
            places=5
        )

        self.assertEqual(
            sum(data["confusion_matrix"].values()),
            12379
        )

    # Test 8: Invalid requests
    def test_error_handling(self):

        cases = [
            ("/investigate/dataco/999999999", 404),
            ("/records/dataco?limit=101", 422),
            ("/records/source/unknown", 422)
        ]

        for endpoint, expected_status in cases:

            with self.subTest(endpoint=endpoint):

                with self.assertRaises(HTTPError) as error:

                    get_json(endpoint)

                self.assertEqual(
                    error.exception.code,
                    expected_status
                )


if __name__ == "__main__":

    unittest.main(verbosity=2)