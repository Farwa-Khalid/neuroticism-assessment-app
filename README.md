# Neuroticism Assessment App

Web app (React + FastAPI) around the RAG neuroticism assessment engine.
Research prototype only. It is not a diagnosis.

The engine lives in its own repo and is fetched by `backend/sync_rag.py`:
https://github.com/Farwa-Khalid/RAG-Neuroticism-.git

## Setup (Windows PowerShell)

Work only in one folder, for example `C:\dev\neuroticism-assessment-app`.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
Copy-Item .env.example .env      # then add GEMINI_API_KEY and GEMINI_MODEL
python sync_rag.py               # clones the engine, puts the model in place
python check_rag.py              # should end with PASS
python -m uvicorn app.main:app --reload --port 8000
```

Use `python -m pip` and `python -m uvicorn` if Windows blocks `pip.exe` or `uvicorn.exe`.

The embedding model (all-mpnet-base-v2) is too large for GitHub. Put its files in
`model/mpnet_embedder/` at the project root, or let `sync_rag.py` download it.

## Frontend (React + Vite + Tailwind)

```powershell
cd frontend
npm install
npm run dev        # http://localhost:5173 (needs the backend running on port 8000)
```

`package.json` swaps Rollup and esbuild for their WebAssembly versions, because some
Windows policies block the compiled ones. Fonts are installed from npm (no external requests).

## Run with Docker (public link)

Every push to `main` runs GitHub Actions (`.github/workflows/ci.yml`): the
backend tests and the frontend build, then, if both pass, a Docker image is
built and pushed to `ghcr.io/farwa-khalid/neuroticism-assessment-app`. The
image is public and holds nothing private: the ML model is downloaded from
the private Hugging Face repository when the app starts.

The app runs on an AWS EC2 server (t3.small, Ubuntu 24.04, Docker, 2 GB
swap) in `~/chatbot`, with the same `compose.yaml` and the three files below.
It can also run on any PC with Docker Desktop. Three files are not in git and
must exist first:

- `backend/.env`: copy `backend/.env.example` and fill in `GEMINI_API_KEY`.
- `secrets/hf_token.txt`: a Hugging Face read token, the value only
  (`hf_...`), given to the running app to download the ML model.
- `secrets/ngrok.env`: one line, `NGROK_AUTHTOKEN=...` (from the ngrok
  dashboard), used only by the ngrok container.

```
docker compose pull              # download the newest image from ghcr.io
docker compose up -d             # start the app and ngrok
docker compose ps                # chatbot should show (healthy)
docker compose logs chatbot      # should include "Retrieval index built: 92 passages"
docker compose logs ngrok        # should show "started tunnel"
docker compose down              # stop everything
```

The public link is https://roast-tightwad-creatable.ngrok-free.dev (ngrok
free plan). It stays the same after restarts, but works only while the server
is running. The ngrok address can be online from one place at a time, so stop
it on any other machine (`docker compose down`) before starting it elsewhere.
Visitors first see an ngrok notice page once and click **Visit**. The free
plan allows 20,000 requests and 1 GB per month.

- On the machine running it, the app is at http://localhost:8000 only.
- Usage limits (`LIMIT_SESSIONS_PER_HOUR`, `LIMIT_MESSAGES_PER_HOUR`,
  `LIMIT_MESSAGES_PER_DAY`) can be set in `backend/.env`.

## Updating the server

**Automatic nightly update.** Every night at 03:00 Pakistan time (22:00 UTC,
the server's clock), cron runs [`deploy/update.sh`](deploy/update.sh) on the
server. It pulls the newest image from ghcr.io, restarts the app only if the
image changed, and deletes old images so the disk does not fill up. Each run
is logged in `~/chatbot/update.log`. So after a push, once all three jobs in
the Actions tab are green, the server installs the new version the next night
without any action. Use the manual commands below only for an urgent fix.

On the server:

```bash
crontab -l                      # show the schedule
tail -20 ~/chatbot/update.log   # what the last runs did
~/chatbot/update.sh             # update right now
```

To set it up on a new server, copy the script and add the schedule (PowerShell
on your PC, then on the server):

```powershell
scp -i <key> deploy/update.sh ubuntu@<server-ip>:~/chatbot/
```

```bash
chmod 700 ~/chatbot/update.sh
crontab -e    # add this line, then save:
# 0 22 * * * $HOME/chatbot/update.sh >> $HOME/chatbot/update.log 2>&1
```

In the commands below, `<key>` is the SSH key file
(`$HOME\.ssh\chatbot-key.pem`) and `<server-ip>` is the server's public IPv4
address from the EC2 console. Run them in PowerShell on your PC (prompt
`PS C:\...>`). If you are already logged in to the server (prompt
`ubuntu@ip-...:~$`), run only the part inside the quotes.

**App code changed** (backend or frontend):

1. Commit and push to `main`.
2. Wait until all three jobs in the Actions tab are green.
3. The nightly update installs it. To update right away instead:
   ```powershell
   ssh -i <key> ubuntu@<server-ip> '~/chatbot/update.sh'
   ```

The app restarts in about 30 to 40 seconds. Conversations in progress are
lost, because sessions are kept in memory, so update when nobody is chatting.

**RAG engine changed** (the `RAG-Neuroticism-` repository): the engine is
copied into the image when GitHub builds it, and a push to the engine's
repository does not start a build. After pushing the engine, open this
repository's Actions tab, choose **CI**, then **Run workflow**. When all three
jobs are green, the nightly update installs it (or update right away as
above).

**A setting or secret changed** (`backend/.env`, `secrets/hf_token.txt`,
`secrets/ngrok.env`): these files are never in git, so copy the changed file
yourself, then restart:

```powershell
scp -i <key> backend/.env ubuntu@<server-ip>:~/chatbot/backend/
ssh -i <key> ubuntu@<server-ip> 'cd ~/chatbot && docker compose up -d --force-recreate'
```

For a token file, copy it to `~/chatbot/secrets/` instead.

**`compose.yaml` changed**: commit and push it, then copy it and apply:

```powershell
scp -i <key> compose.yaml ubuntu@<server-ip>:~/chatbot/
ssh -i <key> ubuntu@<server-ip> 'cd ~/chatbot && docker compose up -d'
```

**Going back to an older version**: on the package page (GitHub profile, then
Packages), copy the commit id tag of the last version that worked. On the
server, replace `:latest` with that tag in `~/chatbot/compose.yaml`
(`nano compose.yaml`; Ctrl+O saves, Ctrl+X exits), then run
`docker compose up -d`.

**Monthly maintenance**: log in to the server and run
`sudo apt update && sudo apt upgrade -y`, then `sudo reboot`. Docker starts by
itself and brings the app and ngrok back within about a minute.

**SSH stops connecting** ("Connection timed out"): the home internet address
has probably changed. In the EC2 console, edit the instance's security group
and set the port 22 rule's source to **My IP** again.

**Credits**: the AWS Free plan account closes when its credits run out or
after 6 months, so check Cost and usage on the console home page regularly
and download the study data before then.

## Status

- Phase 1 inspection: done
- Phase 2 backend skeleton and engine connection: done
- Phase 3 chat routes, sessions, scoring: done
- Phase 4 frontend (landing page, agreement dialog, chat, results): done
- Phase 5-6 integration checks, deployment: done
  - Backend tests and frontend build run in GitHub Actions on every push
  - Docker image published to ghcr.io; runs on an AWS EC2 server with Docker Compose
  - Public through ngrok, with per-visitor and daily usage limits
