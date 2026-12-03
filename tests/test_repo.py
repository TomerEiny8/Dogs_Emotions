"""Repository hygiene: no large or forbidden files tracked by git."""
import subprocess

from src.config import REPO_ROOT

MAX_BYTES = 20 * 1024 * 1024
FORBIDDEN_SUFFIXES = (".avi", ".mp4", ".arch", ".xlsx", ".pt", ".pkl", ".npy", ".npz", ".h5")


def tracked_files():
    out = subprocess.run(["git", "ls-files", "-z"], cwd=REPO_ROOT, capture_output=True, check=True)
    return [p for p in out.stdout.decode("utf-8").split("\0") if p]


def test_no_tracked_file_over_20mb():
    big = [(p, (REPO_ROOT / p).stat().st_size) for p in tracked_files()
           if (REPO_ROOT / p).exists() and (REPO_ROOT / p).stat().st_size > MAX_BYTES]
    assert not big, f"files over 20 MB tracked by git: {big}"


def test_no_forbidden_files_tracked():
    files = tracked_files()
    bad = [p for p in files if p.lower().endswith(FORBIDDEN_SUFFIXES)
           or p.endswith("labels.csv") or p.endswith("(1).csv")
           or p == "configs/paths.yaml" or p.split("/")[-1].startswith(".env")]
    assert not bad, f"forbidden files tracked: {bad}"
