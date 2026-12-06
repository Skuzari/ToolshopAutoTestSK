"""Start a private copy of Toolshop in Docker and wait until it is ready.

Used by CI; also works locally with Docker Desktop:  python scripts/start_toolshop.py
Only the standard library is used, so it can run while the dependencies are installing.
"""
import base64
import os
import secrets
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

COMPOSE_FILE = Path(__file__).resolve().parents[1] / "ci" / "toolshop" / "docker-compose.yml"
API_URL = "http://localhost:8091"
WEB_URL = "http://localhost:4200"
READY_TIMEOUT_SECONDS = 180
POLL_SECONDS = 2


def throwaway_credentials() -> dict:
    """New values on every start, so nothing secret is stored in the repository."""
    return {
        "APP_KEY": "base64:" + base64.b64encode(secrets.token_bytes(32)).decode(),
        "JWT_SECRET": secrets.token_hex(32),
        "DB_PASSWORD": secrets.token_hex(16),
        "DB_ROOT_PASSWORD": secrets.token_hex(16),
    }


def compose(env: dict, *args: str, **kwargs) -> subprocess.CompletedProcess:
    return subprocess.run(["docker", "compose", "-f", str(COMPOSE_FILE), *args], env=env, **kwargs)


def seed_database(env: dict) -> None:
    """Fails until the database accepts connections."""
    result = compose(
        env, "exec", "-T", "laravel-api", "php", "artisan", "migrate:fresh", "--seed", "--force",
        capture_output=True, text=True, timeout=READY_TIMEOUT_SECONDS,
    )
    if result.returncode != 0:
        raise RuntimeError((result.stdout + result.stderr)[-2000:])


def request(url: str) -> None:
    with urllib.request.urlopen(url, timeout=10):
        pass


def wait_for(description: str, attempt, deadline: float) -> None:
    """Repeat `attempt` until it stops raising or the deadline passes."""
    while True:
        try:
            attempt()
            print(f"Ready: {description}", flush=True)
            return
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            if time.monotonic() >= deadline:
                raise RuntimeError(f"Timed out waiting for the {description}: {error}") from error
            time.sleep(POLL_SECONDS)  # polling interval between readiness checks


def main() -> int:
    credentials = throwaway_credentials()
    if os.getenv("GITHUB_ACTIONS"):
        for value in credentials.values():
            print(f"::add-mask::{value}", flush=True)  # hidden in the public job log
    env = {**os.environ, **credentials}
    started = time.monotonic()
    compose(env, "down", "--volumes", check=True)
    compose(env, "up", "--detach", "--quiet-pull", check=True)
    deadline = time.monotonic() + READY_TIMEOUT_SECONDS
    try:
        wait_for("seeded database", lambda: seed_database(env), deadline)
        wait_for("API", lambda: request(f"{API_URL}/status"), deadline)
        wait_for("web application", lambda: request(WEB_URL), deadline)
    except RuntimeError as error:
        print(error, file=sys.stderr, flush=True)
        compose(env, "logs", "--tail", "60")
        return 1
    print(f"Toolshop started in {time.monotonic() - started:.0f}s: {WEB_URL} (API {API_URL})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
