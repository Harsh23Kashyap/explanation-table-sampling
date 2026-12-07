"""Run one expensive command and keep a gzip receipt of it: receipted.py <receipt path> <timeout s> -- <command ...>."""
import sys

sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

receipt_path, timeout = sys.argv[1], int(sys.argv[2])
cmd = sys.argv[4:] if sys.argv[3] == "--" else sys.argv[3:]
r = integrity.run_with_receipt(cmd, receipt_path, timeout=timeout)
sys.stdout.write(r["stdout"])
sys.stderr.write(r["stderr"])
print(f"receipt {receipt_path}: returncode {r['returncode']}, timed_out {r['timed_out']}, {r['seconds']} s", file=sys.stderr)
sys.exit(r["returncode"] if r["returncode"] is not None else 124)
