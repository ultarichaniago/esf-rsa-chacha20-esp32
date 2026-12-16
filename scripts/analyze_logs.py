#!/usr/bin/env python3
"""
Reproduce the summary statistics reported in the manuscript from the raw
ESP32 serial logs in ../logs/.

For each scenario log (S1-S4) the script reports:
  - ESF-RSA key parameters (k, n, u, v and the bit length of n and v)
  - correctness rate (decrypted record == plaintext record)
  - mean and sample standard deviation of the four timed operations (ms)
  - mean estimated energy per record (J), as printed by the firmware

Usage:
    python3 analyze_logs.py            # analyse all logs in ../logs
    python3 analyze_logs.py file.log   # analyse one log
"""
import re
import statistics
import sys
from pathlib import Path

FIELDS = {
    "esf_enc": r"ESF ENC TIME \(us\):\s*(\d+)",
    "cha_enc": r"CHACHA ENC TIME \(us\):\s*(\d+)",
    "esf_dec": r"ESF DEC TIME \(us\):\s*(\d+)",
    "cha_dec": r"CHACHA DEC TIME \(us\):\s*(\d+)",
}
LABELS = {
    "esf_enc": "ESF-RSA encryption",
    "esf_dec": "ESF-RSA decryption",
    "cha_enc": "ChaCha20 encryption",
    "cha_dec": "ChaCha20 decryption",
}


def parse_key(text):
    key = {}
    for name in ("k", "p", "q", "n", "w", "u", "v"):
        m = re.search(rf"^{name}\s*:\s*(\d+)\s*$", text, flags=re.M)
        if m:
            key[name] = int(m.group(1))
    return key


def parse_records(text):
    """Split the log into per-record blocks starting at '===== DATA ====='."""
    body = text.split("===== SUMMARY =====")[0]
    return body.split("===== DATA =====")[1:]


def analyse(path):
    text = Path(path).read_text(encoding="utf-8")
    key = parse_key(text)
    blocks = parse_records(text)

    times = {f: [] for f in FIELDS}
    energy = []
    correct = 0
    for b in blocks:
        for f, pat in FIELDS.items():
            m = re.search(pat, b)
            if m:
                times[f].append(int(m.group(1)))
        m = re.search(r"ENERGY \(J\):\s*([\d.]+)", b)
        if m:
            energy.append(float(m.group(1)))
        pt = re.search(r"PLAINTEXT:\s*\n(.*)", b)
        dt = re.search(r"DECRYPT:\s*\n(.*)", b)
        if pt and dt and pt.group(1).strip() == dt.group(1).strip():
            correct += 1

    n_rec = len(blocks)
    print(f"=== {Path(path).name} ===")
    if key:
        print(
            f"k = {key.get('k')}, n = {key.get('n')} ({key['n'].bit_length()} bits), "
            f"u = {key.get('u')}, v = {key.get('v')} ({key['v'].bit_length()} bits)"
        )
    print(f"records = {n_rec}, correct = {correct}, CR = {100.0 * correct / n_rec:.1f}%")
    for f in ("esf_enc", "esf_dec", "cha_enc", "cha_dec"):
        vals = [t / 1000.0 for t in times[f]]  # microseconds -> milliseconds
        mean = statistics.mean(vals)
        sd = statistics.stdev(vals) if len(vals) > 1 else 0.0
        print(f"  {LABELS[f]:<22} mean = {mean:.4f} ms   SD = {sd:.4f} ms")
    if energy:
        print(f"  Estimated energy       mean = {statistics.mean(energy):.6f} J per record")
    print()


def main():
    if len(sys.argv) > 1:
        paths = sys.argv[1:]
    else:
        log_dir = Path(__file__).resolve().parent.parent / "logs"
        paths = sorted(str(p) for p in log_dir.glob("S*_k*_N*.log"))
    for p in paths:
        analyse(p)


if __name__ == "__main__":
    main()
