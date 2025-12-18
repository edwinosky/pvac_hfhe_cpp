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

def egcd(a, b):
    if a == 0: return (b, 0, 1)
    else: g, y, x = egcd(b % a, a); return (g, x - (b // a) * y, y)
def modinv(a, m): return egcd(a, m)[1] % m

P = (1 << 127) - 1

# VALORES RAW (Obtenidos de tu ejecución de solve_layers.cpp)
A0 = 120557470127122292296827015761659437866
A1 = 136479823810444696609082330622058883878
B0 = 32694397202400463118413701052801459887
B1 = 165766626842370019525391160075784428855

# Reconstruimos la fracción de máscaras y valores+máscaras
Ratio_m = (A1 * modinv(B1, P)) % P
m_A, m_B = rational_reconstruction(Ratio_m, P)

Ratio_vm = (A0 * modinv(B0, P)) % P
vm_A, vm_B = rational_reconstruction(Ratio_vm, P)

# Calculamos mensajes
v_A = vm_A - m_A
v_B = vm_B - m_B

print(f"v_A (Raw): {v_A}")
print(f"v_B (Raw): {v_B}")

# IMPORTANTE: Manejo de signo
# Si v_B es negativo, en C++ (uint64) se representa como el complemento a 2.
v_A_u64 = v_A & ((1<<64)-1)
v_B_u64 = v_B & ((1<<64)-1)

print(f"v_A (u64): {v_A_u64}")
print(f"v_B (u64): {v_B_u64}")

Suma = (v_A_u64 + v_B_u64) & ((1<<64)-1)
print(f"\n>>> RESULTADO FINAL (SUMA): {Suma}")
