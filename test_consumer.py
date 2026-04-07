"""
Consumer Contract Test for the User API.

Defines expectations for GET /users/1 and generates a pact file
in the pacts/ directory for publishing to the Pact Broker.
"""

import atexit
import os
import unittest

import pytest
from pact import Consumer, Like, Provider

PACT_MOCK_HOST = "localhost"
PACT_MOCK_PORT = 1234
PACT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pacts")

pact = Consumer("UserConsumer").has_pact_with(
    Provider("UserProvider"),
    host_name=PACT_MOCK_HOST,
    port=PACT_MOCK_PORT,
    pact_dir=PACT_DIR,
)

pact.start_service()
atexit.register(pact.stop_service)


class TestUserConsumer:
    """Contract tests for the User API consumer."""

    def test_get_user_by_id(self):
        """Verify consumer expectation for GET /users/1."""
        expected_response = {
            "id": Like(1),
            "name": Like("John Doe"),
        }

        (
            pact.given("a user with ID 1 exists")
            .upon_receiving("a request for user with ID 1")
            .with_request("get", "/users/1")
            .will_respond_with(200, body=expected_response)
        )

        with pact:
            import requests

            result = requests.get(
                f"http://{PACT_MOCK_HOST}:{PACT_MOCK_PORT}/users/1",
                timeout=10,
            )

        assert result.status_code == 200
        data = result.json()
        assert isinstance(data["id"], int)
        assert isinstance(data["name"], str)
        print(f"\n[PASS] Consumer contract test passed. Response: {data}")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "-s"])
