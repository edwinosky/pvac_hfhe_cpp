def egcd(a, b):
    if a == 0:
        return (b, 0, 1)
    else:
        g, y, x = egcd(b % a, a)
        return (g, x - (b // a) * y, y)

def modinv(a, m):
    g, x, y = egcd(a, m)
    if g != 1:
        raise Exception('modular inverse does not exist')
    else:
        return x % m

def rational_reconstruction(n, m):
    # Intenta encontrar a/b tal que a/b = n mod m
    # Donde a, b < sqrt(m/2)
    # P = 2^127 - 1 approx 1.7e38. Sqrt approx 1.3e19.
    # 64-bit integers son 1.8e19. Estamos en el limite, pero debe funcionar.
    
    v = (m, 0)
    w = (n, 1)
    
    while w[0] > 2**64: # Limite heuristico para numerador
        q = v[0] // w[0]
        z = (v[0] % w[0], v[1] - q * w[1])
        v = w
        w = z
        
    return w[0], w[1]

# 1. Definir el Campo P
P = (1 << 127) - 1

# 2. Tus valores RAW obtenidos del modo estricto (A y B)
# FILE A
A_lo = 17757349622261812817
A_hi = 4710647587990489575
A_val = (A_hi << 64) | A_lo

# FILE B
B_lo = 14109275462195594215
B_hi = 1535221634297128675
B_val = (B_hi << 64) | B_lo

print(f"[*] Analizando valores en Fp (P=2^127-1)...")
print(f"A_raw: {A_val}")
print(f"B_raw: {B_val}")

# 3. Hipotesis: R_A = R_B. Calculamos Ratio = A / B
try:
    B_inv = modinv(B_val, P)
    Ratio = (A_val * B_inv) % P
    print(f"[*] Ratio A/B mod P: {Ratio}")
    
    # 4. Recuperar Numerador y Denominador
    num, den = rational_reconstruction(Ratio, P)
    
    # Ajustar signos si es necesario (el alg puede devolver negativos mod P)
    if den < 0:
        den = -den
        num = -num
    
    # den es 'v_B' (o proporcional), num es 'v_A' (o proporcional)
    # Como rational_reconstruction devuelve la fraccion simplificada, 
    # podria haber un factor comun, pero probemos directo.
    
    # Convertir a positivos de Python
    while num < 0: num += P
    while den < 0: den += P
    
    print("\n[!] RESULTADOS CANDIDATOS (Rational Reconstruction):")
    print(f"Posible v_A (Numerador):   {num}")
    print(f"Posible v_B (Denominador): {den}")
    
    # Verificar consistencia
    # Si A = v_A * R y B = v_B * R
    # Entonces R = A * v_A^-1
    R_check_A = (A_val * modinv(num, P)) % P
    R_check_B = (B_val * modinv(den, P)) % P
    
    if R_check_A == R_check_B:
        print("\n[+] CONFIRMADO: Ambos archivos comparten el mismo factor de escala R.")
        print(f"    Factor R recuperado: {R_check_A}")
        
        sum_val = (num + den) % (2**64)
        print(f"\n>>> SOLUCION FINAL (Suma): {sum_val}")
        print(f">>> A Decrypted: {num}")
        print(f">>> B Decrypted: {den}")
        
    else:
        print("\n[-] La hipotesis R_A = R_B no parece exacta, o hay un factor extra.")
        print(f"R_A: {R_check_A}")
        print(f"R_B: {R_check_B}")

except Exception as e:
    print(f"Error: {e}")
