import sys

def egcd(a, b):
    if a == 0: return (b, 0, 1)
    else: g, y, x = egcd(b % a, a); return (g, x - (b // a) * y, y)
def modinv(a, m): return egcd(a, m)[1] % m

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

# --- DATOS RAW ---
A0 = 120557470127122292296827015761659437866
A1 = 136479823810444696609082330622058883878
B0 = 32694397202400463118413701052801459887
B1 = 165766626842370019525391160075784428855

# --- NONCES ---
# A
NA0_lo = 0x6e918f6173b9f851; NA0_hi = 0xbce69b60e3e62bca
NA1_lo = 0x07031cfa466b7e45; NA1_hi = 0x370c20f7131ab657
# B
NB0_lo = 0x765284c5b36ea5f9; NB0_hi = 0xda4926008ed7b208
NB1_lo = 0x4f81ea99891b8e21; NB1_hi = 0xc0545585a9d3ca4d

# Variantes de Interpretacion del Nonce
nonces = [
    ("Full 128", NA0_lo + (NA0_hi << 64), NA1_lo + (NA1_hi << 64), NB0_lo + (NB0_hi << 64), NB1_lo + (NB1_hi << 64)),
    ("Low 64", NA0_lo, NA1_lo, NB0_lo, NB1_lo),
    ("High 64", NA0_hi, NA1_hi, NB0_hi, NB1_hi),
    ("XOR", NA0_lo ^ NA0_hi, NA1_lo ^ NA1_hi, NB0_lo ^ NB0_hi, NB1_lo ^ NB1_hi)
]

print("--- BUSCANDO PATRONES PERFECTOS ---")

for label, nA0, nA1, nB0, nB1 in nonces:
    # 1. Corregir capas
    # S = L0 + L1 * (N0/N1)
    F_A = (nA0 * modinv(nA1, P)) % P
    S_A = (A0 + A1 * F_A) % P
    
    F_B = (nB0 * modinv(nB1, P)) % P
    S_B = (B0 + B1 * F_B) % P
    
    # 2. Ratio Cruzado
    # Ratio = (S_A / S_B) * (NB0 / NA0)
    Correction = (nB0 * modinv(nA0, P)) % P
    Ratio = (S_A * modinv(S_B, P) * Correction) % P
    
    res = rational_reconstruction(Ratio, P)
    if res:
        vA, vB = res
        vA &= (1<<64)-1
        vB &= (1<<64)-1
        
        # Check patterns
        print(f"\nMode: {label}")
        print(f"  vA: 0x{vA:016X}")
        print(f"  vB: 0x{vB:016X}")
        print(f"  Sum: {(vA+vB) & ((1<<64)-1)}")
        
        # Check if vA/vB is 1/2 (Test values)
        # Ratio 1/2 = 0.5. vA*2 = vB?
        if vB == vA * 2:
            print("  [!!!] MATCH CON VALORES TEST (1 y 2) [!!!]")
