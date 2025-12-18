def egcd(a, b):
    if a == 0: return (b, 0, 1)
    else: g, y, x = egcd(b % a, a); return (g, x - (b // a) * y, y)
def modinv(a, m): return egcd(a, m)[1] % m

P = (1 << 127) - 1

# VALORES RAW DE B (Correctos)
B0 = 32694397202400463118413701052801459887
B1 = 165766626842370019525391160075784428855

# Ratio Observado
# Ratio = B0/B1 = -(v+m)/m = -v/m - 1
# => Ratio + 1 = -v/m
# => m = -v / (Ratio + 1)
Ratio = (B0 * modinv(B1, P)) % P
Denom = (Ratio + 1) % P
InvDenom = modinv(Denom, P)

print("--- PROBANDO DICCIONARIO PARA B ---")

# Lista de palabras probables (Strings de hasta 8 chars para caber en uint64)
words = [
    b"Winner", b"winner", b"Dinner", b"dinner", 
    b"Chicken", b"chicken", b"Loser", b"loser",
    b"Octra", b"octra", b"Bounty", b"bounty",
    b"Second", b"second", b"Prize", b"prize",
    b"Error", b"error", b"R", b"r",
    b"Winner!", b"Dinner!",
    # Patrones de bytes
    b"\x00\x00\x00\x00\x00\x00\x00\x01", # 1
    b"\x00\x00\x00\x00\x00\x00\x00\x02", # 2
]

# Agregar versiones con prefijos/sufijos comunes (padding)
candidates = []
for w in words:
    # Little Endian (estándar)
    val = int.from_bytes(w, 'little')
    candidates.append((w.decode('utf-8', 'ignore'), val))
    # Big Endian
    val_be = int.from_bytes(w, 'big')
    candidates.append((w.decode('utf-8', 'ignore')+"_BE", val_be))

# Agregar el valor de A por si B es copia de A
candidates.append(("SAME_AS_A", 8238807999188098338))

for label, v_candidate in candidates:
    # Calculamos la máscara 'm' requerida para que este sea el mensaje
    # m = -v / (Ratio + 1)
    m_req = (-v_candidate * InvDenom) % P
    
    # HEURÍSTICA:
    # Si 'm' es la máscara correcta, debería tener alguna propiedad "bonita"
    # O simplemente ser "recuperable" via reconstrucción racional simple.
    # Pero más fácil: Chequeamos si m_req es "pequeño" o tiene estructura.
    # Como m es ruido aleatorio, esto es difícil.
    
    # MEJOR ENFOQUE: Inversa.
    # Si asumimos v_candidate, entonces m está fijado.
    # Verificamos si B0 = R(v+m) y B1 = R(-m) tienen sentido con el R de A.
    pass

# ENFOQUE ALTERNATIVO: USAR R DE 'A'
# Si A = "Winner", calculamos R_A
A0 = 120557470127122292296827015761659437866
A1 = 136479823810444696609082330622058883878
v_A = 8238807999188098338 # Winner
# SumA = A0+A1 = R_A * v_A
SumA = (A0 + A1) % P
R_A = (SumA * modinv(v_A, P)) % P

print(f"Factor R extraído de A: {R_A}")

# Ahora aplicamos este R a B
# SumB = B0+B1 = R_B * v_B
# Si R_B = R_A (Mismo PRF/Key), entonces v_B = SumB / R_A
SumB = (B0 + B1) % P
v_B_projected = (SumB * modinv(R_A, P)) % P

print(f"\n[!] PROYECCION DE B USANDO R DE A:")
print(f"Decimal: {v_B_projected}")
try:
    print(f"Hex:     0x{v_B_projected:X}")
    print(f"Bytes:   {int(v_B_projected).to_bytes(8, 'little')}")
except:
    print("No cabe en 64 bits o error de conversion")

# Chequear si es pequeño (quizás negativo mod P)
if v_B_projected > P//2:
    v_B_neg = v_B_projected - P
    print(f"Decimal (Negativo): {v_B_neg}")
