# Lab 3 (local): a real parallel run
1. `make camel-up`, then `curl -X DELETE localhost:8085/_admin/journal`.
2. `make legacy-run` (old side).
3. Send the same data through the new side:
```bash
python3 tools/generate_data.py --out /tmp/prun --zip
docker compose cp /tmp/prun/BTP.zip sftp:/home/itk/indir/parallel.zip
make camel-logs      # wait for UPLOADED, then Ctrl-C
make reconcile
```
4. Change one cell in a CSV, zip it again, upload, and read the difference report.

If step 3 says DUPLICATE, the data was already processed: use `--seed` or `--rows` to change it.
