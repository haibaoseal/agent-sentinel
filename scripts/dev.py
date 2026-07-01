import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    npm = shutil.which("npm")
    if npm is None:
        print("npm is required to run the web dev server.")
        return 1

    env = os.environ.copy()
    env.setdefault("NEXT_PUBLIC_API_BASE_URL", "http://127.0.0.1:8000")

    processes = [
        subprocess.Popen(
            [
                sys.executable,
                "-m",
                "uvicorn",
                "app.main:app",
                "--app-dir",
                "apps/api",
                "--reload",
                "--host",
                "0.0.0.0",
                "--port",
                "8000",
            ],
            cwd=root,
            env=env,
        ),
        subprocess.Popen(
            [npm, "run", "dev", "--", "--hostname", "0.0.0.0", "--port", "3000"],
            cwd=root / "apps" / "web",
            env=env,
        ),
    ]

    try:
        while True:
            for process in processes:
                if process.poll() is not None:
                    return process.returncode or 0
            time.sleep(1)
    except KeyboardInterrupt:
        for process in processes:
            if process.poll() is None:
                process.send_signal(signal.SIGTERM)
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
