
import unittest
from unittest.mock import patch, Mock

import requests
from services import geoapify


class TestGeoapifyEdgeCases(unittest.TestCase):

    def setUp(self):
        self.url = geoapify.PLACES_URL
        self.params = {"limit": 20}

        key_patch = patch.object(
            geoapify,
            "GEOAPIFY_API_KEY",
            "mock-test-key"
        )

        key_patch.start()
        self.addCleanup(key_patch.stop)

    def make_response(self, status=200, data=None):
        response = Mock()
        response.status_code = status

        if status >= 400:
            response.raise_for_status.side_effect = (
                requests.HTTPError(response=response)
            )

        response.json.return_value = (
            data if data is not None else {"features": []}
        )

        return response

    @patch("services.geoapify.time.sleep")
    @patch("services.geoapify.requests.get")
    def test_normal_request(self, mock_get, mock_sleep):
        mock_get.return_value = self.make_response()

        result = geoapify.geoapify_request(
            self.url, self.params
        )

        self.assertEqual(result, {"features": []})
        self.assertEqual(mock_get.call_count, 1)
        mock_sleep.assert_not_called()

    @patch("services.geoapify.time.sleep")
    @patch("services.geoapify.requests.get")
    def test_timeout_then_success(self, mock_get, mock_sleep):
        mock_get.side_effect = [
            requests.Timeout(),
            self.make_response()
        ]

        result = geoapify.geoapify_request(
            self.url, self.params
        )

        self.assertEqual(result, {"features": []})
        self.assertEqual(mock_get.call_count, 2)
        mock_sleep.assert_called_once_with(1)

    @patch("services.geoapify.time.sleep")
    @patch("services.geoapify.requests.get")
    def test_persistent_timeout(self, mock_get, mock_sleep):
        mock_get.side_effect = requests.Timeout()

        with self.assertRaises(geoapify.PlacesServiceError):
            geoapify.geoapify_request(
                self.url, self.params
            )

        self.assertEqual(mock_get.call_count, 2)
        mock_sleep.assert_called_once_with(1)

    @patch("services.geoapify.time.sleep")
    @patch("services.geoapify.requests.get")
    def test_connection_recovery(self, mock_get, mock_sleep):
        mock_get.side_effect = [
            requests.ConnectionError(),
            self.make_response()
        ]

        result = geoapify.geoapify_request(
            self.url, self.params
        )

        self.assertEqual(result, {"features": []})
        self.assertEqual(mock_get.call_count, 2)
        mock_sleep.assert_called_once_with(1)

    @patch("services.geoapify.time.sleep")
    @patch("services.geoapify.requests.get")
    def test_server_error_recovery(self, mock_get, mock_sleep):
        for status in [500, 502, 503, 504]:
            with self.subTest(status=status):
                mock_get.reset_mock()
                mock_sleep.reset_mock()

                mock_get.side_effect = [
                    self.make_response(status),
                    self.make_response()
                ]

                result = geoapify.geoapify_request(
                    self.url, self.params
                )

                self.assertEqual(result, {"features": []})
                self.assertEqual(mock_get.call_count, 2)
                mock_sleep.assert_called_once_with(1)

    @patch("services.geoapify.time.sleep")
    @patch("services.geoapify.requests.get")
    def test_persistent_server_error(self, mock_get, mock_sleep):
        mock_get.return_value = self.make_response(503)

        with self.assertRaises(geoapify.PlacesServiceError):
            geoapify.geoapify_request(
                self.url, self.params
            )

        self.assertEqual(mock_get.call_count, 2)
        mock_sleep.assert_called_once_with(1)

    @patch("services.geoapify.time.sleep")
    @patch("services.geoapify.requests.get")
    def test_non_retryable_errors(self, mock_get, mock_sleep):
        for status in [400, 401, 403, 404, 429]:
            with self.subTest(status=status):
                mock_get.reset_mock()
                mock_sleep.reset_mock()

                mock_get.return_value = self.make_response(
                    status
                )

                with self.assertRaises(
                    geoapify.PlacesServiceError
                ):
                    geoapify.geoapify_request(
                        self.url, self.params
                    )

                self.assertEqual(mock_get.call_count, 1)
                mock_sleep.assert_not_called()

    @patch("services.geoapify.time.sleep")
    @patch("services.geoapify.requests.get")
    def test_invalid_json(self, mock_get, mock_sleep):
        response = self.make_response()
        response.json.side_effect = ValueError("Invalid JSON")
        mock_get.return_value = response

        with self.assertRaises(geoapify.PlacesServiceError):
            geoapify.geoapify_request(
                self.url, self.params
            )

        self.assertEqual(mock_get.call_count, 1)
        mock_sleep.assert_not_called()

    @patch("services.geoapify.requests.get")
    def test_missing_api_key(self, mock_get):
        with patch.object(geoapify, "GEOAPIFY_API_KEY", None):
            with self.assertRaises(geoapify.PlacesServiceError):
                geoapify.geoapify_request(
                    self.url, self.params
                )

        mock_get.assert_not_called()

    @patch("services.geoapify.geoapify_request")
    def test_empty_verification_result(self, mock_request):
        mock_request.return_value = {"features": []}

        result = geoapify.get_place_details("test-place-id")

        self.assertIsNone(result)
        mock_request.assert_called_once()

    @patch("services.geoapify.geoapify_request")
    def test_incomplete_verification(self, mock_request):
        mock_request.return_value = {
            "features": [
                {
                    "properties": {
                        "feature_type": "details",
                        "place_id": "test-place-id"
                    }
                }
            ]
        }

        result = geoapify.get_place_details("test-place-id")

        self.assertIsNone(result)
        mock_request.assert_called_once()

    @patch("services.geoapify.geoapify_request")
    def test_successful_verification(self, mock_request):
        mock_request.return_value = {
            "features": [
                {
                    "properties": {
                        "feature_type": "details",
                        "place_id": "test-place-id",
                        "name": "Test Cafe",
                        "formatted": "Seoul, South Korea",
                        "lat": 37.5665,
                        "lon": 126.9780
                    }
                }
            ]
        }

        result = geoapify.get_place_details("test-place-id")

        self.assertEqual(result["name"], "Test Cafe")
        self.assertEqual(result["source"], "geoapify")
        self.assertEqual(
            result["external_place_id"],
            "test-place-id"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
