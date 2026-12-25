"""从任意工作目录复核三个实验。独立进程运行每组，保留失败状态和日志。"""
from pathlib import Path
import os
import subprocess
import sys

ROOT = Path(__file__).resolve().parent


def main():
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1",
               PYTHONDONTWRITEBYTECODE="1")
    failures = []
    for folder in ("step-height", "vision", "models"):
        print(f"\n== {folder} ==", flush=True)
        try:
            status = subprocess.run(
                [sys.executable, "-W", "error::FutureWarning", "-m", "unittest",
                 "-v", "test_" + {"step-height": "step_height", "vision": "circle",
                                 "models": "compare"}[folder]],
                cwd=ROOT / folder, env=env, timeout=90, check=False)
            if status.returncode:
                failures.append(folder)
        except subprocess.TimeoutExpired:
            failures.append(folder + " (timeout)")
    if failures:
        print("Failed:", ", ".join(failures), file=sys.stderr)
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
