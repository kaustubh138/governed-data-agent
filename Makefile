.PHONY: data data-create data-stop test-data

data: ## Start Postgres and load the demo data, replacing what is there
	@./data/load.sh data/demo.sql

data-stop: ## Stop Postgres and delete its data
	@docker compose down --volumes

data-create: ## Make data/demo.sql again from Odoo. Dates change, so this isn't part of normal use
	@./data/create.sh

test-data: ## Test the demo data, in a separate container
	@uv run pytest -m db tests/test_demo_data.py
