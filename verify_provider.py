"""
Provider Verification Script.

Fetches pacts from the Pact Broker and verifies them against
a deployed provider. Results are published back to the broker.
"""

import os
import sys
import time

from dotenv import load_dotenv
from pact import Verifier

load_dotenv()

PACT_BROKER_URL = os.getenv("PACT_BROKER_URL", "http://localhost:9292")
PROVIDER_BASE_URL = os.getenv("PROVIDER_BASE_URL", "https://your-deployed-api.com")
PROVIDER_APP_VERSION = os.getenv("CONSUMER_VERSION", "1.0.0")

MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 5


def verify_provider(retries: int = MAX_RETRIES) -> bool:
    """
    Verify pacts from the broker against the deployed provider.

    Retries up to `retries` times on transient failures.
    Returns True on success, False on failure.
    """
    verifier = Verifier(
        provider="UserProvider",
        provider_base_url=PROVIDER_BASE_URL,
    )

    print("=" * 60)
    print("Pact Provider Verification")
    print("=" * 60)
    print(f"  Broker URL   : {PACT_BROKER_URL}")
    print(f"  Provider URL : {PROVIDER_BASE_URL}")
    print(f"  App Version  : {PROVIDER_APP_VERSION}")
    print(f"  Max Retries  : {retries}")
    print("=" * 60)

    for attempt in range(1, retries + 1):
        print(f"\n--- Attempt {attempt}/{retries} ---")
        try:
            return_code, output = verifier.verify_with_broker(
                broker_url=PACT_BROKER_URL,
                publish_version=PROVIDER_APP_VERSION,
                publish_verification_results=True,
                enable_pending=True,
            )

            print(f"\nVerifier output:\n{output}")

            if return_code == 0:
                print("\n[SUCCESS] Provider verification PASSED.")
                return True

            print(f"\n[FAILED] Verification returned code {return_code}.")

        except Exception as exc:
            print(f"\n[ERROR] Verification attempt {attempt} failed: {exc}")

        if attempt < retries:
            print(f"Retrying in {RETRY_DELAY_SECONDS} seconds...")
            time.sleep(RETRY_DELAY_SECONDS)

    print("\n[FAILED] All verification attempts exhausted.")
    return False


def main() -> None:
    success = verify_provider()
    if not success:
        print("\nProvider verification FAILED. Exiting with code 1.")
        sys.exit(1)
    print("\nProvider verification completed successfully.")
    sys.exit(0)


if __name__ == "__main__":
    main()
