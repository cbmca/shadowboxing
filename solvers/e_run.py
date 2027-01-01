"""Run one command with a time limit (kills only its own child)."""
import subprocess, sys
try:
    subprocess.run(sys.argv[2:], timeout=float(sys.argv[1]))
except subprocess.TimeoutExpired:
    print("TIMEOUT", flush=True)
