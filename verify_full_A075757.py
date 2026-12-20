import os, subprocess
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

print(f"PARI/GP tasks (<= {MIN_ECPP_DIGITS} digits): {len(pari_tasks)}", flush=True)
print(f"CM ECPP tasks (> {MIN_ECPP_DIGITS} digits): {len(ecpp_tasks)}", flush=True)

gp_script = "check_pari.gp"
with open(gp_script, "w") as gp:
    gp.write("default(parisizemax, 2000000000);\n{\n")
    for n, k, s in pari_tasks:
        gp.write(f'  if(!isprime({s}), print("PARI ERROR at n={n} k={k}"); quit(1));\n')
    gp.write('  print("ALL PARI/GP PROOFS OK!");\n  quit(0);\n}\n')

subprocess.run(["gp", "-q", gp_script], check=True)

for n, k, s in ecpp_tasks:
    cert_file = os.path.join(CERT_DIR, f"n{n}_k{k}.cert")
    cmd = ["mpirun", "--oversubscribe", "-np", "4", "ecpp-mpi", "-t", "-c", "-n", s, "-f", cert_file]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not os.path.exists(cert_file):
        raise RuntimeError(f"ECPP failed at n={n}, k={k}:\n{res.stdout}\n{res.stderr}")
    for ext in (".cert1", ".cert2"):
        if os.path.exists(cert_file + ext):
            os.remove(cert_file + ext)
    print(f"ECPP OK & VERIFIED: n={n}, k={k} ({len(s)} digits)", flush=True)

print("100% VERIFICATION COMPLETE!", flush=True)
