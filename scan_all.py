import sys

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

def check_value(val, label):
    # Check 1: Small number
    if abs(val) < 10000:
        print(f"[!] FOUND SMALL NUMBER in {label}: {val}")
        return True
    
    # Check 2: ASCII
    try:
        val_u = val & ((1<<64)-1)
        b = val_u.to_bytes(8, 'little')
        # Check if mostly printable
        printable = sum(1 for c in b if 32 <= c <= 126)
        if printable >= 6: # Si 6 de 8 letras son legibles
            print(f"[!] FOUND ASCII TEXT in {label}: {b} (Int: {val})")
            return True
    except:
        pass
    return False

P = (1 << 127) - 1

# VALORES RAW (Correctos)
A0 = 120557470127122292296827015761659437866
A1 = 136479823810444696609082330622058883878
B0 = 32694397202400463118413701052801459887
B1 = 165766626842370019525391160075784428855

# Lista de valores
vals = {
    "A0": A0, "A1": A1, 
    "B0": B0, "B1": B1,
    "SumA": (A0+A1)%P, "SumB": (B0+B1)%P,
    "DiffA": (A0-A1)%P, "DiffB": (B0-B1)%P
}

print("--- ESCANEANDO RELACIONES ---")

found = False
keys = list(vals.keys())
for i in range(len(keys)):
    for j in range(len(keys)):
        if i == j: continue
        
        k1 = keys[i]
        k2 = keys[j]
        v1 = vals[k1]
        v2 = vals[k2]
        
        # Probar Ratio v1/v2
        Ratio = (v1 * modinv(v2, P)) % P
        res = rational_reconstruction(Ratio, P)
        
        if res:
            num, den = res
            # Check Numerador
            if check_value(num, f"{k1}/{k2} (NUM)"): found = True
            # Check Denominador
            if check_value(den, f"{k1}/{k2} (DEN)"): found = True

if not found:
    print("No se encontraron textos claros ni numeros pequeños.")
    print("Probando suma directa de candidatos previos...")
    # Intento final con los valores '9572...' por si acaso era la respuesta y el issue 82 fallo por otra cosa.
