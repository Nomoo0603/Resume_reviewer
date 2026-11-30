# Local Docker demo

Start Docker Desktop, then run these commands from the repository root. Generate
a private key once, saved in a local `.env` file:

```sh
python3 -c "from pathlib import Path; import secrets; p = Path('.env'); p.touch(mode=0o600, exist_ok=False); p.write_text('SECRET_KEY=' + secrets.token_hex(32) + '\n')"
docker compose build
docker compose run --rm web python -m flask --app app init-db
docker compose up -d
```

The key command refuses to overwrite an existing `.env`. If you already have one,
generate a value with `python3 -c "import secrets; print(secrets.token_hex(32))"`
and set `SECRET_KEY` in that file. Keep it private and keep the same key on later
starts. Compose reads it automatically and refuses to start if the value is empty.
Both Git and the Docker build exclude `.env`; do not paste its contents into a PR.

Open http://localhost:5001. Initialize only the first time. If tables already
exist, initialization refuses to overwrite them. Subsequent starts use
`docker compose up -d --build`. The named volume stores accounts, resumes, and
comments. `docker compose down` retains this volume. Adding `-v` deletes its data.

## Back up and restore into a separate volume

First register two test accounts, submit a fictional resume from one, and leave a
comment from the other. Record the resume's URL and keep the login details private.
Create a consistent SQLite backup in a folder on your computer, outside the data
volume:

```sh
mkdir -p backups
docker compose run --rm -v "$PWD/backups:/backups" web python -m flask --app app backup-db --backup /backups/before-recovery.sqlite
```

The command refuses to overwrite an existing backup; choose a new filename for
each snapshot. `backups/` is excluded from Git and the image. Copy backups to a
separate trusted location if you need protection against losing this computer.

Restore into a **new Compose project** called `resume-recovery`. It gets a separate
named volume. The original app and volume are preserved. If you have used that
project name before, choose a different name in both commands below.

```sh
docker compose -p resume-recovery run --rm -v "$PWD/backups:/backups:ro" web sh -c 'test ! -e "$DATABASE_PATH" && cp /backups/before-recovery.sqlite "$DATABASE_PATH"'
APP_PORT=5002 docker compose -p resume-recovery up -d --build
```

The restore command refuses an existing destination. Do not run `init-db` on the
restored database. Open http://localhost:5002/ready and check it says `ready`. In a
fresh browser session, sign in as each test account and open the saved resume URL
using port 5002. Both should see the resume and comment saved before the backup.
Changes made after the backup should still be on the original app at port 5001,
and should not be on the recovered app. Log in again when switching ports because
browsers share cookies across ports on localhost.

Stop the recovery app with `docker compose -p resume-recovery down`. This retains
the recovered volume too. Never use `down -v` on the original project during this
exercise.

If an existing local database predates a schema change, stop the app first and
use the supported upgrade command with a new backup filename:

```sh
docker compose stop web
docker compose run --rm -v "$PWD/backups:/backups" web python -m flask --app app upgrade-db --backup /backups/before-upgrade.sqlite
docker compose up -d
```

## Render

After #94 and this PR are reviewed and merged, choose `main` and Docker as the
runtime. Set a random, stable `SECRET_KEY`, `COOKIE_SECURE=true`, and a persistent
Postgres `DATABASE_URL` in Render's environment settings. Compose is for the local
demo; Render builds the Dockerfile directly. Initialize an empty hosted database
once with `init-db` before directing users there. Do not put initialization in the
build or start command. See VERCEL.md for the shared Postgres setup.

Free Render web services lose local SQLite files on restart, redeploy, or sleep.
A named Docker volume on your computer does not provide storage for Render.
Existing hosted SQLite data needs a separately tested transfer. The backup and
restore commands above are specifically for local SQLite, not Postgres.

The Dockerfile uses Render's `PORT` when provided. Set `/ready` as the health
check and enable automatic deploys from the selected branch. Before sharing the
link, verify two-account login, a resume and a peer comment, then redeploy and
confirm both accounts can still read the same discussion. A `/health` response
only confirms the web server; `/ready` checks the database as well.
