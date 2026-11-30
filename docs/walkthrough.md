# Walkthrough: run it and verify it

Needs: Docker Desktop running, Python 3.12+, `make`, `curl`, `zip`, `openssl`.
Ports used: 2222, 3300, 8085, 9095, 9876.

## One command
```bash
git clone https://github.com/vishalrath0d/ariba-itk-to-integration-suite
cd ariba-itk-to-integration-suite
make demo
```
The first run downloads images and takes several minutes. Success means you see all of:
all Python tests passed, `groovy tests: OK`, `camel e2e: all checks passed`,
`RECONCILED: CamelLocal matches LegacyITK`, and every line under *Where to verify* says `UP`.

## Step by step

### 0. Start, one command at a time
```bash
make reset      # clean start (safe on a first run); otherwise old files count as duplicates
make doctor     # prerequisites
make env        # create .env with random local passwords
make venv       # Python test tools
make up         # Ariba stand-in, SFTP, Prometheus, Grafana
docker compose ps
make test       # Python and Groovy tests
make camel-up   # the new upload flow
docker compose logs camel | grep Started    # repeat until it prints
make status     # every line should say UP
```
Optional automated check of six behaviours: `make camel-e2e`.

Load the local passwords once per terminal, for the commands below:
```bash
set -a; source .env; set +a
```

### 1. The legacy estate
```bash
make assess && cat docs/migration/interface-inventory.md
```
Verify: four interfaces, each with schedule, owner, impact and migration wave. Source: `legacy-itk/`.

### 2. A legacy upload
```bash
curl -s -X DELETE localhost:8085/_admin/journal    # empty the upload record
make legacy-run
ls legacy-itk/data/incremental-masterdata/OutDir/success legacy-itk/data/incremental-masterdata/logs
curl -s localhost:8085/_admin/journal | python3 -m json.tool
```
Verify: `http=200` in the output, a dated folder in `success`, and a journal entry with `"client": "LegacyITK"`.

### 3. The new flow
```bash
python3 tools/generate_data.py --out /tmp/walk --zip --rows 12
docker compose cp /tmp/walk/BTP.zip sftp:/home/itk/indir/walk.zip
docker compose logs camel | grep -E 'UPLOADED|DUPLICATE' | tail -3
docker compose exec sftp ls /home/itk/indir
```
Verify: `UPLOADED walk.zip`, `indir` is empty, and a journal entry with `"client": "CamelLocal"`.

Wait about 10 seconds after each copy. Run the same two `docker compose cp` and `logs` commands again: `DUPLICATE skipped`.

### 4. A permanent error
```bash
curl -s -X POST 'localhost:8085/_admin/faults?count=1&status=401'
python3 tools/generate_data.py --out /tmp/walk --zip --rows 13
docker compose cp /tmp/walk/BTP.zip sftp:/home/itk/indir/denied.zip
sleep 10; docker compose exec sftp ls /home/itk/logdir
docker compose exec sftp cat /home/itk/logdir/denied.zip.error.txt
```
Verify: the ZIP and its `.error.txt` are in `logdir`, saying `PERMANENT status=401`.

### 5. A temporary outage
```bash
curl -s -X POST 'localhost:8085/_admin/faults?count=4&status=503'
python3 tools/generate_data.py --out /tmp/walk --zip --rows 14
docker compose cp /tmp/walk/BTP.zip sftp:/home/itk/indir/outage.zip
sleep 20; docker compose logs camel | grep -E 'TRANSIENT, file|UPLOADED outage' | cut -c1-200
```
Verify: a `TRANSIENT ... status=503` line, then `UPLOADED outage.zip` on a later poll.

### 6. Parallel run
```bash
make parallel-run
```
Verify: `RECONCILED`. This is the evidence you would show before a cutover.

### 7. Monitoring
- http://localhost:9095/targets: `ariba-stub` and `camel` are UP.
- http://localhost:9095/alerts: `AribaUploadRejected` turns firing for about 10 minutes after step 4.
- http://localhost:3300/d/integration: uploads by status, rows, rejects, Camel exchanges.
  The *Cloud Integration messages* panel stays empty until there is a tenant.

## What this does not verify
Nothing here runs on SAP Cloud Integration or against Ariba. The flow build guides, API Management
policies, Cloud Connector steps, `deploy` workflow and tenant monitoring have not been run.

## Troubleshooting
| Symptom | Fix |
|---|---|
| `port is already allocated` | `lsof -i :<port>`, stop that program |
| `required variable ... is missing` | `make env` |
| SFTP host key or login errors after changing `.env` | `make reset`, then `make demo` |
| `DUPLICATE skipped` unexpectedly | same file contents as before: change `--rows` |
| Anything else | `docker compose logs <service>` |

## Finish
```bash
make down      # stop
make reset     # also delete volumes and generated data
```
