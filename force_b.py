from Crypto.Util.number import long_to_bytes, bytes_to_long

def egcd(a, b):
    if a == 0: return (b, 0, 1)
    else: g, y, x = egcd(b % a, a); return (g, x - (b // a) * y, y)
def modinv(a, m): return egcd(a, m)[1] % m

P = (1 << 127) - 1

# VALORES RAW DE LAS CAPAS (Confirmados correctos)
A0 = 120557470127122292296827015761659437866
A1 = 136479823810444696609082330622058883878
B0 = 32694397202400463118413701052801459887
B1 = 165766626842370019525391160075784428855

# Sumas Totales (Eliminan Mascaras)
SumA = (A0 + A1) % P
SumB = (B0 + B1) % P

# Ratio Global = v_A / v_B
# Por tanto: v_B = v_A * (SumB / SumA)
InvSumA = modinv(SumA, P)
FactorConversion = (SumB * InvSumA) % P

print("--- FUERZA BRUTA INTELIGENTE ---")

# Vamos a probar variantes de la palabra "Winner" para A, 
# y ver cual genera un B perfecto (pequeño o texto).

candidates_A = [
    8238807999188098338, # El valor "rWinner"" que encontramos antes
    bytes_to_long(b"Winner"),
    bytes_to_long(b"winner"),
    bytes_to_long(b"Winner\0"),
    bytes_to_long(b"Winner\0\0"),
    bytes_to_long(b"TheWinner"),
]

for val_A in candidates_A:
    # Calculamos B asumiendo que este A es el correcto
    val_B = (val_A * FactorConversion) % P
    
    # Chequeamos si B cabe en 64 bits (Unsigned)
    if val_B < 2**64:
        print(f"\n[!] MATCH ENCONTRADO CON A = {val_A}")
        try:
            print(f"    Texto A: {long_to_bytes(val_A)}")
        except: print("    Texto A: (Binary)")
            
        print(f"    Calculado B (Decimal): {val_B}")
        print(f"    Calculado B (Hex):     0x{val_B:X}")
        try:
            print(f"    TEXTO B: {long_to_bytes(val_B)}")
        except:
            pass
        
        # Calcular Suma
        suma = (val_A + val_B) & ((1<<64)-1)
        print(f"    >>> SUMA SUGERIDA: {suma}")
