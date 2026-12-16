# Trial-division factorization of an ESF-RSA modulus n (manuscript Table 5).
# Original script used in the study (Python 3.12.4, MacBook Air M2).
# Usage: python3 trial_division.py   then enter n, e.g. 8037877609 for k = 16.
#
# Each candidate p from 2 to sqrt(n) is counted as one iteration; a candidate
# is tested as a divisor only if it is prime, and the cofactor q = n / p must
# also be prime. The reported time therefore includes these primality checks.

import time
from math import sqrt

# =========================================================
# CEK BILANGAN PRIMA
# =========================================================
def is_prime(num):

    if num < 2:
        return False

    for i in range(2, int(sqrt(num)) + 1):
        if num % i == 0:
            return False

    return True


# =========================================================
# TRIAL DIVISION FACTORIZATION
# =========================================================
def trial_division_factorization(n):

    print("===================================")
    print(" TRIAL DIVISION ESF RSA FACTORIZATION")
    print("===================================")
    print(f"Target n : {n}")
    print()

    start_time = time.time()

    iteration = 0

    # hanya cek sampai sqrt(n)
    limit = int(sqrt(n)) + 1

    for p in range(2, limit):

        iteration += 1

        # harus prima
        if is_prime(p):

            # cek apakah membagi n
            if n % p == 0:

                q = n // p

                # q juga harus prima
                if is_prime(q):

                    end_time = time.time()
                    total_time = end_time - start_time

                    print("===================================")
                    print(" SUCCESS")
                    print("===================================")
                    print(f"p ditemukan : {p}")
                    print(f"q ditemukan : {q}")
                    print(f"Verifikasi : {p} x {q} = {p*q}")
                    print(f"Waktu pencarian : {total_time:.6f} detik")
                    print(f"Jumlah iterasi : {iteration}")

                    return

    end_time = time.time()
    total_time = end_time - start_time

    print("===================================")
    print(" FAILED")
    print("===================================")
    print("Faktor prima tidak ditemukan")
    print(f"Waktu berjalan : {total_time:.6f} detik")
    print(f"Jumlah iterasi : {iteration}")


# =========================================================
# INPUT USER
# =========================================================
n = int(input("Masukkan nilai n ESF RSA: "))

trial_division_factorization(n)
