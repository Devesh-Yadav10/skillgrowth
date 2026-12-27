.PHONY: lint check lock up up-https

lint:
	.venv/bin/ruff check .
	.venv/bin/ruff format --check .
	cd frontend && npm run lint

check: lint
	.venv/bin/pytest -q
	cd frontend && npm run test
	cd frontend && npm run build

# Regenerate the hash-pinned requirements*.txt from requirements*.in.
# pip refuses to install any package whose hash doesn't match, so a
# tampered or swapped release on PyPI fails the install instead of running.
LOCK = uvx --python 3.12 --from pip-tools pip-compile --quiet --generate-hashes --strip-extras --allow-unsafe
lock:
	$(LOCK) -o requirements.txt requirements.in
	$(LOCK) -o requirements-dev.txt requirements-dev.in

# Plain HTTP on :8000 (the default). Stops the HTTPS front if it was running.
up:
	docker compose up --build -d
	docker compose --profile https rm -s -f caddy

# Same, plus HTTPS on the home network via Caddy's local CA (see "Using it
# from your phone" in the README).
up-https:
	docker compose --profile https up --build -d
