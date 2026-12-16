# ESF-RSA + ChaCha20 Hybrid Encryption on ESP32

Source code, raw serial logs, synthetic dataset, and analysis scripts for the manuscript:

> U. E. Chania, P. Sihombing, and M. A. Budiman, "Performance and Weaknesses of Hybrid Encryption for Medical Checkup Records on a Microcontroller," *International Journal of Basic and Applied Science (IJOBAS)*, under review.

> **Warning: research code only.** This implementation is intentionally reproduced *as evaluated in the study*, including its weaknesses: small experimental RSA moduli (33–58 bits), Arduino `random()` seeded with `analogRead(0)`, unpadded per-word RSA encapsulation, and no authentication. It must **not** be used to protect real data. See Section 3.4 of the manuscript.

## Repository structure

```
firmware/
  S1_k16_N500/S1_k16_N500.ino      Scenario S1: k = 16, 500 records
  S2_k28_N500/S2_k28_N500.ino      Scenario S2: k = 28, 500 records
  S3_k16_N1000/S3_k16_N1000.ino    Scenario S3: k = 16, 1,000 records
  S4_k28_N1000/S4_k28_N1000.ino    Scenario S4: k = 28, 1,000 records
logs/
  S1_k16_N500.log ... S4_k28_N1000.log   Raw ESP32 serial output (one per scenario)
  factorization_trial_division.log       Trial-division output for k = 8, 16, 28
data/
  dataset_500.csv                  Synthetic records used in S1 and S2
  dataset_1000.csv                 Synthetic records used in S3 and S4
scripts/
  analyze_logs.py                  Recomputes Table 3 statistics from the logs
  trial_division.py                Trial-division factorization (Table 5)
```

## Mapping to the manuscript

| Manuscript item | Source in this repository |
|---|---|
| Table 2 (configuration, RNG calls) | `firmware/*.ino` |
| Table 3 (execution time, energy) | `logs/S*.log` → `scripts/analyze_logs.py` |
| Correctness rate (CR = 100%) | `logs/S*.log` → `scripts/analyze_logs.py` |
| Section 3.1 exponent lengths (u = 3; v = 31 and 55 bits) | key header of each log |
| Table 4 (implementation weaknesses F1–F4) | `firmware/*.ino` and `logs/S*.log` |
| Table 5 (trial-division factorization) | `logs/factorization_trial_division.log`, `scripts/trial_division.py` |

## Hardware and software

- ESP32 development board (ESP32-D0WD-V3, revision v3.1, dual-core Xtensa LX6, 240 MHz, 520 KB SRAM) with CP2102 USB–serial bridge; Wi-Fi and Bluetooth not initialized
- Arduino IDE 2.3.10, Arduino-ESP32 core 3.3.10, default compiler optimization
- Serial Monitor at 115200 baud; host: Mac computer via USB Type-C
- Factorization and log analysis: Python 3.12.4 on a MacBook Air (Apple M2, 8 GB RAM, macOS 15.3)

## Reproducing the experiments

1. Open one of the `firmware/S*/` sketches in Arduino IDE, select the ESP32 board, and upload.
2. Open the Serial Monitor at 115200 baud and save the complete output to a text file.
3. Run `python3 scripts/analyze_logs.py your_log.log` to compute correctness, mean, and SD for each operation.

Because keys and nonces are generated at run time, individual timings will differ slightly from the published logs; the published values in the manuscript are computed from the logs in `logs/`.

To reproduce the published statistics directly:

```
python3 scripts/analyze_logs.py
```

To reproduce the factorization results, run `python3 scripts/trial_division.py` and enter the modulus n printed in the key header of a log (e.g. 8037877609 for k = 16).

## Notes on the firmware files

- `S4_k28_N1000.ino` is the original sketch used for scenario S4.
- `S1`, `S2`, and `S3` were prepared from the S4 sketch, because the original sketches for these scenarios are no longer available. The cryptographic code is identical; only the parameter `k` (line 168), the record count `totalData`, and the record list `dataList` differ. The records were copied verbatim from the corresponding serial logs, and the key parameters in each log match the stated `k`.
- The line printing `>>> VERSI S4 ...` exists only in S4, as in the original log.

## Dataset

All records are **synthetic**. Names, phone numbers, and clinical values were generated for testing and do not belong to real persons. Each record contains: patient ID, name, age, sex, phone number, systolic and diastolic blood pressure, heart rate, and glucose.

## License

Released under the MIT License (see `LICENSE`).
