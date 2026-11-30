# Lab 1 (local)
Run `make up` and `make legacy-run` once, then in one terminal: `set -a; source .env; set +a`.
```bash
D=legacy-itk/data/incremental-masterdata
newbatch(){ python3 tools/generate_data.py --out $D/InDir/batch0; }
run(){ legacy-itk/bin/aribafiletransfer.sh legacy-itk/options/incremental-masterdata.sh; }
```
1. Predict the HTTP code, number of attempts and destination folder, then:
   `newbatch; ARIBA_SHARED_SECRET=wrong run`
2. `docker compose stop ariba-stub; newbatch; run`. Why does it retry now?
3. `docker compose start ariba-stub`, recover and rerun:
   `mv "$(ls -d $D/OutDir/failure/batch0.* | tail -1)" $D/InDir/batch0; run`
