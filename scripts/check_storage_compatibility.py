"""Check that candidate code can read the hosted schema before updating the site."""
import os
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from backend.app import create_app

if not os.getenv("DATABASE_URL"):
    raise SystemExit("DEPLOY_DATABASE_URL is missing. The deployment was not updated.")

app = create_app()
try:
    if app.test_client().get("/ready").status_code != 200:
        raise SystemExit("Hosted schema is unavailable or incompatible. Review migrations before deploying.")
    print("Hosted database is compatible. No schema or data changes were made.")
finally:
    app.extensions["database_engine"].dispose()
