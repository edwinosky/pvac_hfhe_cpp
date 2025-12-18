import sys

# --- UTILIDADES MATEMÁTICAS ---
def egcd(a, b):
    if a == 0: return (b, 0, 1)
    else: g, y, x = egcd(b % a, a); return (g, x - (b // a) * y, y)

def modinv(a, m):
    g, x, y = egcd(a, m)
    if g != 1: return 0
    return x % m

def rational_reconstruction(n, m):
    v = (m, 0)
    w = (n, 1)
    LIMIT = 2**64
    while w[0] > LIMIT:
        if w[0] == 0: return None
        q = v[0] // w[0]
        z = (v[0] % w[0], v[1] - q * w[1])
        v = w
        w = z
    return w[0], w[1]

P = (1 << 127) - 1

# --- DATOS RAW DE LAS CAPAS (Turno 16) ---
# Layer Values (Fp elements)
A_L0 = 120557470127122292296827015761659437866
A_L1 = 136479823810444696609082330622058883878
B_L0 = 32694397202400463118413701052801459887
B_L1 = 165766626842370019525391160075784428855

# --- DATOS DE NONCES (Turno 18 - inspect output) ---
# Nota: inspect mostro hex. Convertimos a int (Big Endian implicit en print hex visual, 
# pero el struct es little endian. Probaremos ambos).

# FILE A
# Layer 0: 6e918f6173b9f851_bce69b60e3e62bca
# Low: 0x6e918f6173b9f851, High: 0xbce69b60e3e62bca
N_A0_lo = 0x6e918f6173b9f851
N_A0_hi = 0xbce69b60e3e62bca
# Combinado como Fp (lo + hi*2^64) o Seed de 128 bit?
# pvac usa "Seed" struct con ztag(64) + nonce(128). Inspect solo mostro nonce 128.
# Asumiremos que R depende del valor entero de 128 bits del nonce.
N_A0 = N_A0_lo + (N_A0_hi << 64)

# Layer 1: 7031cfa466b7e45_370c20f7131ab657
N_A1_lo = 0x07031cfa466b7e45 # Cuidado con el leading zero visual
N_A1_hi = 0x370c20f7131ab657
N_A1 = N_A1_lo + (N_A1_hi << 64)

# FILE B
# Layer 0: 765284c5b36ea5f9_da4926008ed7b208
N_B0_lo = 0x765284c5b36ea5f9
N_B0_hi = 0xda4926008ed7b208
N_B0 = N_B0_lo + (N_B0_hi << 64)

# Layer 1: 4f81ea99891b8e21_c0545585a9d3ca4d
N_B1_lo = 0x4f81ea99891b8e21
N_B1_hi = 0xc0545585a9d3ca4d
N_B1 = N_B1_lo + (N_B1_hi << 64)

print("--- ATAQUE DE NONCE LINEAL ---")

# Hipotesis: R = K * Nonce mod P
# L0 = (v+m) * K * N0
# L1 = -m * K * N1
# Corregimos L1: L1_corr = L1 * (N0/N1) = -m * K * N0
# Suma = L0 + L1_corr = (v+m-m) * K * N0 = v * K * N0 = v * R0

# Calcular correcciones
def solve_with_nonce(L0, L1, N0, N1):
    # Factor F = N0 / N1
    F = (N0 * modinv(N1, P)) % P
    L1_corr = (L1 * F) % P
    
    # Suma "limpia" de mascara
    S = (L0 + L1_corr) % P
    return S

S_A = solve_with_nonce(A_L0, A_L1, N_A0, N_A1)
S_B = solve_with_nonce(B_L0, B_L1, N_B0, N_B1)

# Ahora tenemos S_A = v_A * R_A0  y  S_B = v_B * R_B0
# Necesitamos eliminar R.
# Ratio = S_A / S_B = (v_A * R_A0) / (v_B * R_B0)
# = (v_A/v_B) * (N_A0/N_B0)
# Asi que Ratio_V = Ratio_S * (N_B0 / N_A0)

Ratio_S = (S_A * modinv(S_B, P)) % P
Correction_N = (N_B0 * modinv(N_A0, P)) % P
Ratio_V = (Ratio_S * Correction_N) % P

print("Intentando reconstruccion racional...")
res = rational_reconstruction(Ratio_V, P)

if res:
    vA, vB = res
    print(f"vA: {vA}")
    print(f"vB: {vB}")
    print(f"Suma: {(vA+vB) & ((1<<64)-1)}")
else:
    print("Fallo la reconstruccion.")
