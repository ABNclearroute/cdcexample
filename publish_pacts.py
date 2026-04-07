"""
Publish pact contracts to the Pact Broker.

Shells out to `pact-broker publish` CLI. The consumer version
is read from the CONSUMER_VERSION environment variable.
"""

import os
import subprocess
import sys

import pact
from dotenv import load_dotenv

load_dotenv()

PACT_BROKER_URL = os.getenv("PACT_BROKER_URL", "http://localhost:9292")
CONSUMER_VERSION = os.getenv("CONSUMER_VERSION", "1.0.0")
PACT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pacts")


def _find_pact_broker_cli() -> str:
    """Resolve the pact-broker binary bundled inside the pact-python package."""
    broker_path = os.path.join(os.path.dirname(pact.__file__), "bin", "pact-broker")
    if os.path.isfile(broker_path):
        return broker_path
    return "pact-broker"


def publish() -> None:
    print("=" * 60)
    print("Publishing Pacts to Broker")
    print("=" * 60)
    print(f"  Broker URL : {PACT_BROKER_URL}")
    print(f"  Version    : {CONSUMER_VERSION}")
    print(f"  Pact Dir   : {PACT_DIR}")
    print("=" * 60)

    broker_cli = _find_pact_broker_cli()

    cmd = [
        broker_cli,
        "publish",
        PACT_DIR,
        f"--broker-base-url={PACT_BROKER_URL}",
        f"--consumer-app-version={CONSUMER_VERSION}",
    ]

    print(f"\nRunning: {' '.join(cmd)}\n")

    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print(result.stderr)
        print("[SUCCESS] Pacts published to broker.")
    except FileNotFoundError:
        print("[ERROR] 'pact-broker' CLI not found.")
        print("Install it via: pip install pact-python  (includes the CLI)")
        sys.exit(1)
    except subprocess.CalledProcessError as exc:
        print(f"[ERROR] Failed to publish pacts (exit code {exc.returncode}).")
        if exc.stdout:
            print(exc.stdout)
        if exc.stderr:
            print(exc.stderr)
        sys.exit(1)


if __name__ == "__main__":
    publish()
