# Engineering Notes

## Assignment #2 Notes — Containerization & Git Workflow

### Biggest Docker Issues Faced & How They Were Solved

1. **SQLite Write Permissions Under a Non-Root Container User**

- **Cause:** Running the runtime stage as a non-root user (`appuser`, UID `10001`) caused SQLite to raise `OperationalError: attempt to write a readonly database` when creating `taskflow.db` and its WAL files (`-wal`, `-shm`) inside `/app/data`, because directories created by `root` are not writable by `appuser`.
- **Solution:** Created `/app/data` explicitly in the runtime stage and ran `chown -R appuser:appgroup /app` prior to `USER appuser`. Using a Docker named volume (`taskflow_data:/app/data`) preserves ownership on initialization and guarantees tasks persist across container restarts and rebuilds.

2. **`HEALTHCHECK` Failing on `python:3.11-slim` Without `curl`**

- **Cause:** The `python:3.11-slim` base image intentionally omits `curl` and `wget` to reduce image size and attack surface, so a `curl`-based healthcheck exits with code `127`.
  - **Solution:** Used Python's built-in `urllib.request.urlopen('http://localhost:8000/health', timeout=3)` directly in `HEALTHCHECK`, eliminating extra `apt-get` installs while keeping health status accurate.

### Most Important Git & GitHub Lesson Learned

- Organizing work into small, meaningful Conventional Commits (`chore:`, `feat:`, `test:`, `docker:`, `ci:`, `docs:`) and merging new automation via a feature branch Pull Request validated by GitHub Actions prevents broken builds from landing on `main` and makes code reviews and rollbacks straightforward.

---

## Assignment #3 Notes — VPS Deployment

### Environment Details

- **Platform / Runtime:** Render Cloud Web Service (Free Instance — `$0 / month`, Docker runtime)
- **Repository & Branch:** `nourmnada2001-afk/TaskFlow-App` (`feat/vps-deploy`)
- **Public URL:** `https://taskflow-app-xucd.onrender.com`
- **Deployment Date:** `2026-12-04`

### Deployment Challenges & Solutions

1. **Platform & Free-Tier Selection Without External VPS Overhead**

- **Issue:** Needed a straightforward public deployment path for the containerized FastAPI + SQLite app (`TaskFlow-App`) without complex cloud VM setup or paid billing requirements.
- **Solution:** Deployed directly from the GitHub repository using Render's Docker runtime on the Free instance (`$0 / month`), verified build logs (`06-render-docker-build-live.png`), service status (`07-render-service-dashboard.png`), and live browser health (`08-vps-live-app.png`).

2. **Database Persistence & Free Instance Spin-Down Behavior**

- **Issue:** Render's free instance can spin down after periods of inactivity (causing up to ~50s cold-start delay on first request) and does not attach a persistent disk by default unless configured.
- **Solution:** Verified `/health` and the web dashboard on `https://taskflow-app-xucd.onrender.com`, while keeping `taskflow_data:/app/data` volume configuration documented for persistent Docker/VPS deployments.

3. **Future Hardening Ideas**

- Configure a persistent disk or external database for production workloads requiring durable state across container restarts and spin-downs.
- Place a reverse proxy with custom domain and HTTPS / rate limiting in front of the service and automate periodic backups.
