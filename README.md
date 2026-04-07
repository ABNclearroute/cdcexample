# Consumer Driven Contract Testing with Pact (Python)

A complete local setup for Consumer Driven Contract (CDC) testing using **pact-python**, **Pact Broker**, and a deployed provider API.

## What Is This Project?

In simple terms, this project tests that two services (a **consumer** and a **provider**) agree on how they talk to each other — without needing both running at the same time.

Here's what happens step by step:

1. **Consumer Test** — We write a test that says: "My app expects to call `GET /users/1` and get back JSON with an `id` (number) and a `name` (string)." This runs against a local mock server and produces a **contract** (a JSON file describing this expectation).

2. **Pact Broker** — A central place (running in Docker on your machine) where contracts are stored. Think of it as a shared folder both sides can access.

3. **Publish** — We push the contract to the broker so the provider side can see it.

4. **Provider Verification** — A script pulls the contract from the broker and replays the request against the real deployed API. If the real API returns a response that matches the contract's shape (right fields, right types), it passes. The result is sent back to the broker.

**Why this matters:** If someone changes the provider API in a way that breaks what the consumer expects, this system catches it automatically — before anything reaches production.

## Project Structure

```
CDC_Example/
├── test_consumer.py      # Consumer contract tests (pytest)
├── verify_provider.py    # Provider verification against broker
├── publish_pacts.py      # Publish pact files to broker
├── docker-compose.yml    # Pact Broker + PostgreSQL
├── requirements.txt      # Python dependencies
├── Makefile              # Convenience commands
├── .env                  # Configuration (broker URL, provider URL, version)
├── pacts/                # Generated pact JSON files
└── README.md
```

## Prerequisites

- Python 3.8+
- Docker & Docker Compose (for running the Pact Broker locally)
- pip

## Step-by-Step Local Setup

### 1. Install Dependencies

```bash
pip install --user -r requirements.txt
```

Or using the Makefile:

```bash
make install
```

### 2. Start the Pact Broker (Docker Compose)

The broker needs a PostgreSQL database. The included `docker-compose.yml` handles both:

```bash
docker compose up -d
```

This starts two containers:
- **postgres** — database for the broker
- **pact-broker** — the broker itself on port 9292

Verify the broker is running:

```bash
curl http://localhost:9292
```

You should see a JSON response with HAL links. You can also open http://localhost:9292 in a browser to view the Pact Broker dashboard.

To stop everything later:

```bash
docker compose down       # stop containers
docker compose down -v    # stop containers AND delete database
```

### 3. Configure Environment

Edit the `.env` file to match your setup:

```dotenv
PACT_BROKER_URL=http://localhost:9292
PROVIDER_BASE_URL=https://jsonplaceholder.typicode.com
CONSUMER_VERSION=1.1.0
```

- `PROVIDER_BASE_URL` — the real API to verify against. We use [JSONPlaceholder](https://jsonplaceholder.typicode.com) as a free public API that serves `GET /users/1`.
- `CONSUMER_VERSION` — bump this every time you change the contract.

### 4. Run Consumer Contract Tests

This generates pact files in the `pacts/` directory:

```bash
pytest test_consumer.py -v -s
```

Or:

```bash
make test
```

You should see output like:

```
[PASS] Consumer contract test passed. Response: {'id': 1, 'name': 'John Doe'}
```

A pact file `userconsumer-userprovider.json` will be generated in `pacts/`.

The test uses `Like()` matchers, which means the contract checks **types** (integer, string) rather than exact values. This lets it pass against any real API that returns the right shape.

### 5. Publish Pacts to the Broker

```bash
make publish
```

Or directly:

```bash
python3 publish_pacts.py
```

After publishing, visit http://localhost:9292 to see the contract in the broker dashboard.

**Important:** If you change the contract content, you must bump `CONSUMER_VERSION` in `.env` before publishing again. The broker rejects republishing the same version with different content.

### 6. Verify Against the Deployed Provider

```bash
make verify
```

Or directly:

```bash
python3 verify_provider.py
```

The verifier fetches pacts from the broker and replays them against `PROVIDER_BASE_URL`. Results are published back to the broker. The script retries up to 3 times on transient failures.

### 7. Full Local Execution Flow (All-in-One)

```bash
make all
```

This runs the complete pipeline:

1. `pytest test_consumer.py` — generate the pact
2. `python3 publish_pacts.py` — publish to broker
3. `python3 verify_provider.py` — verify against the deployed provider

## Makefile Commands

| Command          | Description                            |
|------------------|----------------------------------------|
| `make install`   | Install Python dependencies            |
| `make test`      | Run consumer contract tests            |
| `make publish`   | Publish pacts to broker                |
| `make verify`    | Verify provider against broker pacts   |
| `make all`       | Run test → publish → verify            |
| `make clean`     | Remove generated pacts and caches      |

## How It Works

```
Consumer Test        Pact Broker          Deployed Provider
─────────────       ───────────          ──────────────────
     │                    │                      │
     │  1. Generate pact  │                      │
     │──────────────────>│                      │
     │                    │                      │
     │  2. Publish pact   │                      │
     │──────────────────>│                      │
     │                    │                      │
     │                    │  3. Fetch & verify   │
     │                    │─────────────────────>│
     │                    │                      │
     │                    │  4. Publish results  │
     │                    │<─────────────────────│
     │                    │                      │
```

1. **Consumer tests** define expectations (using type matchers) and generate a pact file.
2. The pact file is **published** to the Pact Broker.
3. The **provider verifier** fetches pacts from the broker and replays them against the real deployed API.
4. Verification results are **published back** to the broker for visibility.

## Troubleshooting

**Broker not reachable:** Make sure Docker Compose is running:

```bash
docker compose ps
```

If the containers are stopped, restart them with `docker compose up -d`.

**Version conflict when publishing:** You'll see an error like "Cannot change the content of the pact for version X." Bump `CONSUMER_VERSION` in `.env` and publish again.

**Provider verification fails with type mismatch:** Make sure your consumer test uses `Like()` matchers for fields where the exact value doesn't matter — only the type does.

**Provider verification fails with status code mismatch:** Confirm `PROVIDER_BASE_URL` in `.env` points to a running API that serves `GET /users/1`.
