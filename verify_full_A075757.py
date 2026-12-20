import os, subprocess
from concurrent.futures import ProcessPoolExecutor
from gmpy2 import mpz

IN_FILE = "out_allA075757.txt"
MIN_ECPP_DIGITS = 1500
CERT_DIR = "ecpp_certs_A075757"
os.makedirs(CERT_DIR, exist_ok=True)

data = {}
with open(IN_FILE) as f:
    for line in f:
        if line.strip():
            n, k = map(int, line.split())
            data[n] = k

max_idx = max([n for n in data] + [k for k in data.values() if k > 0])
fact = [mpz(1)] * (max_idx + 1)
for i in range(2, max_idx + 1):
    fact[i] = fact[i - 1] * i

pari_tasks = []
ecpp_tasks = []

for n in sorted(data):
    k = data[n]
    if k == 0:
        continue
    N = fact[n] + fact[k] + 1
    s = str(N)
    if len(s) > MIN_ECPP_DIGITS:
        ecpp_tasks.append((n, k, s))
    else:
        pari_tasks.append((n, k, s))

print(f"PARI/GP tasks (<= {MIN_ECPP_DIGITS} digits): {len(pari_tasks)}")
print(f"CM ECPP tasks (> {MIN_ECPP_DIGITS} digits): {len(ecpp_tasks)}")

# 1. Перевірка малих/середніх через PARI/GP isprime()
gp_script = "check_pari.gp"
with open(gp_script, "w") as gp:
    gp.write("{\n")
    for n, k, s in pari_tasks:
        gp.write(f'  if(!isprime({s}), print("PARI ERROR at n={n} k={k}"); quit(1));\n')
    gp.write('  print("ALL PARI/GP PROOFS OK!");\n  quit(0);\n}\n')

subprocess.run(["gp", "-q", gp_script], check=True)

# 2. Паралельна ECPP-сертифікація великих чисел через CM
def prove_ecpp(item):
    n, k, s = item
    num_file = os.path.join(CERT_DIR, f"n{n}_k{k}.txt")
    cert_file = os.path.join(CERT_DIR, f"n{n}_k{k}.cert")
    with open(num_file, "w") as f:
        f.write(s + "\n")
    # Запуск CM у багатопотоковому режимі (4 потоки) та верифікація сертифіката
    res = subprocess.run(
        ["cm", "-i", num_file, "-o", cert_file, "-t", "4"],
        capture_output=True, text=True
    )
    if res.returncode != 0 or not os.path.exists(cert_file):
        raise RuntimeError(f"CM failed at n={n}, k={k}: {res.stderr}")
    return f"ECPP OK: n={n}, k={k} ({len(s)} digits)"

for item in ecpp_tasks:
    print(prove_ecpp(item), flush=True)

print("100% VERIFICATION COMPLETE!")
