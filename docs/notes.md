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
- **VPS Provider / OS:** `<e.g., DigitalOcean / Hetzner — Ubuntu 24.04 LTS>`
- **Public URL:** `http://<VPS_IP>:8000`
- **Deployment Date:** `<YYYY-MM-DD>`

### Deployment Challenges & Solutions

1. **Firewall / Port Exposure**
   - **Issue:** `<e.g., Port 8000 was blocked externally after starting the container>`
   - **Solution:** `<e.g., Opened 8000/tcp via sudo ufw allow 8000/tcp and verified with curl>`

2. **Database Persistence Verification**
   - **Issue:** `<Document testing that tasks survive docker compose down && docker compose up -d>`
   - **Solution:** `<Verified taskflow_data Docker volume retained all SQLite records>`

3. **Future Hardening Ideas**
   - `<e.g., Place Caddy or Nginx reverse proxy in front of port 8000 with HTTPS>`
   - `<e.g., Schedule automated SQLite volume backups>`
