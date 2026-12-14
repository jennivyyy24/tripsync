
import unittest
from unittest.mock import patch, Mock

from flask import Flask

from routes.itineraries import (
    generate_and_save_itineraries
)

from workflows.itinerary_graph import (
    run_itinerary_workflow,
    ItineraryWorkflowError
)


class TestAIFailureCases(unittest.TestCase):

    def setUp(self):
        self.app = Flask(__name__)
        self.app.config["TESTING"] = True

        self.trip_id = 1
        self.user_id = 1

    # Test 1-3: Workflow exception handling

    @patch("workflows.itinerary_graph.build_itinerary_graph")
    def test_workflow_timeout(self, mock_build):
        graph = Mock()
        graph.invoke.side_effect = TimeoutError(
            "Simulated AI timeout"
        )
        mock_build.return_value = graph

        with self.assertRaises(ItineraryWorkflowError) as ctx:
            run_itinerary_workflow(
                self.trip_id,
                self.user_id
            )

        self.assertIsInstance(
            ctx.exception.__cause__,
            TimeoutError
        )

    @patch("workflows.itinerary_graph.build_itinerary_graph")
    def test_workflow_connection_failure(self, mock_build):
        graph = Mock()
        graph.invoke.side_effect = ConnectionError(
            "Simulated provider unavailable"
        )
        mock_build.return_value = graph

        with self.assertRaises(ItineraryWorkflowError):
            run_itinerary_workflow(
                self.trip_id,
                self.user_id
            )

    @patch("workflows.itinerary_graph.build_itinerary_graph")
    def test_workflow_malformed_response(self, mock_build):
        graph = Mock()
        graph.invoke.side_effect = ValueError(
            "Simulated invalid structured response"
        )
        mock_build.return_value = graph

        with self.assertRaises(ItineraryWorkflowError):
            run_itinerary_workflow(
                self.trip_id,
                self.user_id
            )

    # Test 4-7: Route-level failure handling

    @patch("routes.itineraries.save_generated_itineraries")
    @patch("routes.itineraries.run_itinerary_workflow")
    @patch("routes.itineraries.validate_generation_prerequisites")
    @patch("routes.itineraries.calculate_group_statistics")
    @patch("routes.itineraries.get_group_context")
    def test_ai_failure_preserves_existing_results(
        self,
        mock_context,
        mock_statistics,
        mock_prerequisites,
        mock_workflow,
        mock_save
    ):
        mock_context.return_value = {}
        mock_statistics.return_value = {}

        mock_workflow.side_effect = ItineraryWorkflowError(
            "Simulated AI failure"
        )

        with self.app.app_context():
            response, status = generate_and_save_itineraries(
                self.trip_id,
                self.user_id
            )

            data = response.get_json()

        self.assertEqual(status, 500)
        self.assertEqual(
            data["code"],
            "AI_WORKFLOW_FAILED"
        )
        self.assertIn(
            "existing itineraries",
            data["error"]
        )

        mock_save.assert_not_called()

    @patch("routes.itineraries.save_generated_itineraries")
    @patch("routes.itineraries.run_itinerary_workflow")
    @patch("routes.itineraries.validate_generation_prerequisites")
    @patch("routes.itineraries.calculate_group_statistics")
    @patch("routes.itineraries.get_group_context")
    def test_no_valid_itineraries(
        self,
        mock_context,
        mock_statistics,
        mock_prerequisites,
        mock_workflow,
        mock_save
    ):
        mock_context.return_value = {}
        mock_statistics.return_value = {}

        mock_workflow.return_value = {
            "status": "failed",
            "revision_count": 2
        }

        with self.app.app_context():
            response, status = generate_and_save_itineraries(
                self.trip_id,
                self.user_id
            )

            data = response.get_json()

        self.assertEqual(status, 422)
        self.assertEqual(
            data["code"],
            "NO_VALID_ITINERARIES"
        )
        self.assertEqual(data["candidates"], [])
        self.assertEqual(data["alternative_count"], 0)

        mock_save.assert_not_called()

    @patch("routes.itineraries.save_generated_itineraries")
    @patch("routes.itineraries.run_itinerary_workflow")
    @patch("routes.itineraries.validate_generation_prerequisites")
    @patch("routes.itineraries.calculate_group_statistics")
    @patch("routes.itineraries.get_group_context")
    def test_unexpected_workflow_status(
        self,
        mock_context,
        mock_statistics,
        mock_prerequisites,
        mock_workflow,
        mock_save
    ):
        mock_context.return_value = {}
        mock_statistics.return_value = {}

        mock_workflow.return_value = {
            "status": "unexpected"
        }

        with self.app.app_context():
            response, status = generate_and_save_itineraries(
                self.trip_id,
                self.user_id
            )

            data = response.get_json()

        self.assertEqual(status, 500)
        self.assertIn("error", data)

        mock_save.assert_not_called()

    @patch("routes.itineraries.save_generated_itineraries")
    @patch("routes.itineraries.run_itinerary_workflow")
    @patch("routes.itineraries.validate_generation_prerequisites")
    @patch("routes.itineraries.calculate_group_statistics")
    @patch("routes.itineraries.get_group_context")
    def test_sensitive_error_not_exposed(
        self,
        mock_context,
        mock_statistics,
        mock_prerequisites,
        mock_workflow,
        mock_save
    ):
        mock_context.return_value = {}
        mock_statistics.return_value = {}

        sensitive_text = "SIMULATED_PRIVATE_INFORMATION"

        try:
            raise ValueError(sensitive_text)
        except ValueError as exc:
            workflow_error = ItineraryWorkflowError(
                "Simulated workflow failure"
            )
            workflow_error.__cause__ = exc

        mock_workflow.side_effect = workflow_error

        with self.assertLogs(
            self.app.logger,
            level="WARNING"
        ) as logs:

            with self.app.app_context():
                response, status = generate_and_save_itineraries(
                    self.trip_id,
                    self.user_id
                )

                data = response.get_json()

        self.assertEqual(status, 500)

        self.assertNotIn(
            sensitive_text,
            str(data)
        )

        self.assertNotIn(
            sensitive_text,
            "\n".join(logs.output)
        )

        self.assertIn(
            "ValueError",
            "\n".join(logs.output)
        )

        mock_save.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
