.PHONY: install test publish verify all clean

install:
	pip install -r requirements.txt

test:
	pytest test_consumer.py -v -s

publish:
	python3 publish_pacts.py

verify:
	python3 verify_provider.py

all: test publish verify

clean:
	rm -rf pacts/*.json
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name .pytest_cache -exec rm -rf {} + 2>/dev/null || true
