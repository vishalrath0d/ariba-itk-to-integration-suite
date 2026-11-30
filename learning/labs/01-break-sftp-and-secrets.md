# Lab 1 (local)
1. Change `ARIBA_SHARED_SECRET` only in your shell and run the legacy script. Predict the HTTP code, retries and folder first.
2. `docker compose stop ariba-stub`, run again. Why does it retry now?
3. Restart and recover by moving the batch from `OutDir/failure` back to `InDir`.
