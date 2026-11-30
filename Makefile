SHELL := /bin/bash
VENV := .venv/bin

.PHONY: camel-up camel-logs camel-e2e env venv up down test test-py test-groovy legacy-run assess reconcile tenant-monitoring

env:            ## create .env with random local passwords (never overwrites)
	@test -f .env || { cp .env.example .env; for k in ARIBA_SHARED_SECRET SFTP_PASSWORD GRAFANA_PASSWORD; do \
	  sed -i.bak "s/^$$k=.*/$$k=$$(openssl rand -hex 16)/" .env; done; rm -f .env.bak; chmod 600 .env; echo "created .env"; }

venv:
	python3 -m venv .venv && $(VENV)/pip install -q -r ariba-stub/requirements-dev.txt

up: env         ## stub, SFTP, Prometheus, Grafana
	docker compose up -d --build --wait

down:
	docker compose --profile tenant --profile camel down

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
