install:
	uv run --locked pre-commit install

test:
	uv run openfisca test --country-package openfisca_morocco openfisca_morocco/tests

serve-local:
	uv run openfisca serve --country-package openfisca_morocco

explorer-up:
	docker compose -f explorer/docker-compose.yml up --build -d

explorer-down:
	docker compose -f explorer/docker-compose.yml down

explorer-logs:
	docker compose -f explorer/docker-compose.yml logs -f

benchmark:
	uv run python scripts/benchmark.py --households 10000 --repeat 3

check-generated:
	uv run python scripts/build_notebooks.py --check

check-prototype:
	uv run python scripts/encdm_prototype.py --self-check
