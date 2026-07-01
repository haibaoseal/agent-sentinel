import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def test_demo_seed_and_reset_commands_use_temp_database(tmp_path: Path) -> None:
    env = os.environ.copy()
    env["DATABASE_URL"] = f"sqlite:///{tmp_path / 'demo.db'}"
    env["PYTHONPATH"] = str(ROOT / "apps" / "api") + os.pathsep + env.get("PYTHONPATH", "")

    seed = subprocess.run(
        [sys.executable, "-m", "app.demo.seed"],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )
    reset = subprocess.run(
        [sys.executable, "-m", "app.demo.reset"],
        cwd=ROOT,
        env=env,
        text=True,
        capture_output=True,
        check=False,
    )

    assert seed.returncode == 0, seed.stderr
    assert reset.returncode == 0, reset.stderr
    assert '"seeded": true' in seed.stdout
    assert '"reset": true' in reset.stdout
