import sys

def egcd(a, b):
    if a == 0: return (b, 0, 1)
    else: g, y, x = egcd(b % a, a); return (g, x - (b // a) * y, y)
def modinv(a, m): return egcd(a, m)[1] % m

P = (1 << 127) - 1

# VALORES RAW (Sumas de Capas)
# Estos valores eliminan la mascara 'm' y dejan 'v * R'
A0 = 120557470127122292296827015761659437866
A1 = 136479823810444696609082330622058883878
SumA = (A0 + A1) % P

B0 = 32694397202400463118413701052801459887
B1 = 165766626842370019525391160075784428855
SumB = (B0 + B1) % P

print(f"SumA (Raw): {SumA}")
print(f"SumB (Raw): {SumB}")

# Lista de Candidatos para A
candidates = [
    1, 2, 3, 42, 100, 1337,
    # Palabras comunes
    b"a", b"b", b"A", b"B", 
    b"test", b"Test", b"TEST",
    b"hello", b"Hello",
    b"world", b"World",
    b"admin", b"user",
    b"octra", b"Octra",
    b"bounty", b"Bounty",
    b"winner", b"Winner",
    b"chicken", b"Chicken",
    b"dinner", b"Dinner",
    b"pvac", b"PVAC",
    b"secret", b"key", b"flag",
    b"success", b"Success",
    b"done", b"Done",
    # Mensajes del test original
    123456789, 987654321
]

print("\n--- INICIANDO ATAQUE DE DICCIONARIO ---")

for cand in candidates:
    # Convertir a entero
    if isinstance(cand, bytes):
        val_A = int.from_bytes(cand, 'little') # Little Endian standard
        name = cand.decode()
    else:
        val_A = cand
        name = str(cand)
        
    # Asumimos que A es 'val_A'. Calculamos R.
    # SumA = val_A * R  =>  R = SumA * inv(val_A)
    try:
        InvA = modinv(val_A, P)
        R_candidate = (SumA * InvA) % P
        
        # Proyectamos B con este R
        # SumB = val_B * R  =>  val_B = SumB * inv(R)
        InvR = modinv(R_candidate, P)
        val_B = (SumB * InvR) % P
        
        # Analizamos B
        found = False
        
        # 1. Es numero pequeño?
        if val_B < 1000000:
            print(f"[+] MATCH! Si A='{name}', entonces B={val_B} (Small Int)")
            found = True
            
        # 2. Es ASCII?
        if not found:
            try:
                # Check bounds 64 bit
                if val_B < 2**64:
                    b = val_B.to_bytes(8, 'little')
                    # Filtrar caracteres imprimibles
                    if all(32 <= c <= 126 or c == 0 for c in b if c != 0):
                        print(f"[+] MATCH! Si A='{name}', entonces B='{b.decode()}' (ASCII)")
                        found = True
            except: pass
            
        if found:
            SumaTotal = (val_A + val_B) & ((1<<64)-1)
            print(f"    >>> SUMA CANDIDATA: {SumaTotal}")
            
    except Exception as e:
        pass

print("--- FIN ---")
