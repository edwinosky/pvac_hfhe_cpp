import sys

def rational_reconstruction(n, m):
    # a/b = n mod m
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

# Utilidad para imprimir bytes sin libreria Crypto
def print_bytes(val, name):
    try:
        # Convertir a unsigned 64-bit
        val_u = val & ((1<<64)-1)
        # Convertir a bytes (Little Endian es estandar en x86/ARM)
        b_little = val_u.to_bytes(8, 'little')
        # Probar Big Endian tambien
        b_big = val_u.to_bytes(8, 'big')
        
        print(f"Valor {name} (Decimal):  {val}")
        print(f"Valor {name} (Unsigned): {val_u}")
        print(f"Valor {name} (Hex):      0x{val_u:016X}")
        print(f"Bytes {name} (Little):   {b_little}")
        print(f"Bytes {name} (Big):      {b_big}")
    except Exception as e:
        print(f"Error decodificando {name}: {e}")

P = (1 << 127) - 1

# VALORES RAW (Obtenidos de tu ejecucion de solve_layers.cpp)
# Estos son correctos.
A0 = 120557470127122292296827015761659437866
A1 = 136479823810444696609082330622058883878
B0 = 32694397202400463118413701052801459887
B1 = 165766626842370019525391160075784428855

print("--- RECONSTRUCCION CRUZADA (A vs B) ---")

# Ratio de Mascaras (Layer 1)
# m_A / m_B
Ratio_m = (A1 * modinv(B1, P)) % P
m_A, m_B = rational_reconstruction(Ratio_m, P)
print(f"m_A (candidato): {m_A}")
print(f"m_B (candidato): {m_B}")

# Ratio de Valores+Mascaras (Layer 0)
# (v_A + m_A) / (v_B + m_B)
Ratio_vm = (A0 * modinv(B0, P)) % P
vm_A, vm_B = rational_reconstruction(Ratio_vm, P)
print(f"vm_A (candidato): {vm_A}")
print(f"vm_B (candidato): {vm_B}")

# Calculo de V (Mensajes)
# v = vm - m
v_A = vm_A - m_A
v_B = vm_B - m_B

print("\n--- RESULTADOS ---")
print_bytes(v_A, "A")
print_bytes(v_B, "B")

# Suma Final
Suma = (v_A + v_B) & ((1<<64)-1)
print(f"\n>>> SUMA FINAL: {Suma}")
