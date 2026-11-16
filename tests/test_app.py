import json
import os
import unittest
from io import BytesIO
from unittest.mock import patch

from app import SYSTEM_PROMPT, app


class ReplyDraftTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_page_has_one_complaint_box_and_generate_button(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data.count(b"<textarea"), 1)
        self.assertEqual(response.data.count(b"<button"), 1)
        self.assertIn(b"Generate Reply", response.data)

    def test_generates_drafts_for_three_complaint_types(self):
        cases = [
            (
                "My order was delivered late and the food was cold.",
                "We are sorry your order arrived late and cold. Please share your order number so our team can review what happened and follow up.",
            ),
            (
                "The courier marked my parcel delivered but I have not received it.",
                "We are sorry for the concern this has caused. Please send your tracking number and delivery address so we can check the delivery record and investigate.",
            ),
            (
                "The Airbnb room was not clean when we checked in.",
                "We are sorry the room was not ready to the standard you expected. Please share your booking reference and a photo if available so our team can review the issue and help with the next steps.",
            ),
        ]
        provider_responses = [
            BytesIO(json.dumps({"content": [{"type": "text", "text": reply}]}).encode())
            for _, reply in cases
        ]

        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": "test-key"}), patch(
            "app.urllib.request.urlopen", side_effect=provider_responses
        ) as provider_call:
            for complaint, expected_reply in cases:
                with self.subTest(complaint=complaint):
                    response = self.client.post("/api/reply", json={"complaint": complaint})
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.get_json()["reply"], expected_reply)

        first_request = provider_call.call_args_list[0].args[0]
        first_payload = json.loads(first_request.data)
        self.assertEqual(first_request.full_url, "https://api.anthropic.com/v1/messages")
        self.assertIn("Do not blame", first_payload["system"])
        self.assertIn("Do not invent actions", first_payload["system"])
        for call, (complaint, _) in zip(provider_call.call_args_list, cases):
            payload = json.loads(call.args[0].data)
            self.assertEqual(payload["messages"][0]["content"], complaint)

    def test_rejects_empty_complaint(self):
        response = self.client.post("/api/reply", json={"complaint": "  "})
        self.assertEqual(response.status_code, 400)

    def test_requires_provider_key(self):
        with patch.dict(os.environ, {"ANTHROPIC_API_KEY": ""}):
            response = self.client.post(
                "/api/reply",
                json={"complaint": "My delivery never arrived."},
            )
        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()
