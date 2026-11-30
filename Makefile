.DEFAULT_GOAL := help
SHELL := /bin/bash
VENV := .venv/bin

.PHONY: doctor demo parallel-run status reset camel-up camel-logs camel-e2e env venv up down test test-py test-groovy legacy-run assess reconcile tenant-monitoring

env:            ## create .env with random local passwords (never overwrites)
	@test -f .env || { set -e; cp .env.example .env; for k in ARIBA_SHARED_SECRET SFTP_PASSWORD GRAFANA_PASSWORD; do \
	  sed -i.bak "s/^$$k=.*/$$k=$$(openssl rand -hex 16)/" .env; done; rm -f .env.bak; chmod 600 .env; echo "created .env"; }

doctor:         ## check prerequisites
	@for c in docker python3 make curl zip openssl; do command -v $$c >/dev/null || { echo "MISSING: $$c"; exit 1; }; done
	@docker info >/dev/null 2>&1 || { echo "Docker is not running"; exit 1; }
	@echo "prerequisites ok"

demo: doctor venv up test camel-e2e parallel-run  ## everything, from a fresh clone
	@python3 tools/summary.py

parallel-run: camel-up  ## same data through the legacy client and Camel, then compare
	python3 tools/parallel_run.py

status:         ## where to look, and what is up
	@python3 tools/summary.py

reset:          ## remove containers, volumes and generated data (keeps .env)
	@if [ -f .env ]; then docker compose --profile tenant --profile camel down -v; fi
	rm -rf legacy-itk/data connectivity/sftp/known_hosts

venv:
	python3 -m venv .venv && $(VENV)/pip install -q -r ariba-stub/requirements-dev.txt

up: env         ## stub, SFTP, Prometheus, Grafana
	docker compose up -d --build --wait

down:           ## stop containers
	@if [ -f .env ]; then docker compose --profile tenant --profile camel down; fi

camel-up: up    ## local Camel version of the hardened upload
	docker compose exec -T sftp sh -c 'echo "sftp $$(cut -d" " -f1,2 /etc/ssh/ssh_host_ed25519_key.pub)"' > connectivity/sftp/known_hosts
	docker compose --profile camel up -d --build camel

camel-logs:
	docker compose logs -f camel

camel-e2e: camel-up  ## success, bad file, 401, 503, outage, duplicate
	python3 tools/camel_e2e.py

test: test-py test-groovy

test-py:
	cd ariba-stub && ARIBA_SHARED_SECRET=local-demo-secret ../$(VENV)/python -m pytest -q
	cd tools && ../$(VENV)/python -m pytest -q

test-groovy:
	integration/tests/run.sh

legacy-run:     ## generate data and run one legacy job against the stub
	python3 tools/generate_data.py --out legacy-itk/data/incremental-masterdata/InDir/batch0
	set -a; source .env; set +a; legacy-itk/bin/aribafiletransfer.sh legacy-itk/options/incremental-masterdata.sh

assess:
	python3 tools/assess.py

reconcile:
	python3 tools/reconcile.py --new $(or $(NEW),CamelLocal)

tenant-monitoring:
	docker compose --profile tenant up -d --build cpi-exporter

help:
	@grep -hE '^[a-z0-9-]+:.*##' Makefile | sed -E 's/:[^#]*##/\t/' | expand -t 20
