def modinv(a, m):
    # ... (copiar egcd y modinv de siempre) ...
    def egcd(a, b):
        if a == 0: return (b, 0, 1)
        else: g, y, x = egcd(b % a, a); return (g, x - (b // a) * y, y)
    return egcd(a, m)[1] % m

P = (1 << 127) - 1
SumA = (120557470127122292296827015761659437866 + 136479823810444696609082330622058883878) % P
SumB = (32694397202400463118413701052801459887 + 165766626842370019525391160075784428855) % P

# Hipotesis 1: A = 1. Entonces R = SumA.
# B = SumB / SumA
ValB_if_A_is_1 = (SumB * modinv(SumA, P)) % P
print(f"Si A=1, B = {ValB_if_A_is_1}")

# Hipotesis 2: B = 1. Entonces R = SumB.
# A = SumA / SumB
ValA_if_B_is_1 = (SumA * modinv(SumB, P)) % P
print(f"Si B=1, A = {ValA_if_B_is_1}")
