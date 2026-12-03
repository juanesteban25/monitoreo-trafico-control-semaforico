# HAMMING (7,4): ejemplo manual, los 7 sindromes y dos errores en un bloque
# Paridad par, orden (P1, P2, D1, P4, D2, D3, D4). Usa las mismas funciones que M3/M4.
from codificacion_16bits import codificar_hamming_7_4, decodificar_hamming_7_4


def invertir(palabra: str, posicion: int) -> str:
    """Invierte el bit en la posicion 1..7."""
    b = list(palabra)
    b[posicion - 1] = "1" if b[posicion - 1] == "0" else "0"
    return "".join(b)


def sindrome_bits(palabra: str) -> tuple[int, int, int]:
    b = [int(c) for c in palabra]
    return b[0] ^ b[2] ^ b[4] ^ b[6], b[1] ^ b[2] ^ b[5] ^ b[6], b[3] ^ b[4] ^ b[5] ^ b[6]  # S1,S2,S4


datos = "1000"
codigo = codificar_hamming_7_4(datos)
print("1. EJEMPLO DE CODIFICACION")
print(f"   Datos D1D2D3D4 = {datos} -> P1 P2 D1 P4 D2 D3 D4 = {codigo}   (esperado 1110000)")
assert codigo == "1110000"

print("\n2. LOS SIETE ERRORES SIMPLES (palabra original", codigo + ")")
print(f"{'Bit':<4}{'Recibida':<10}{'S1':<3}{'S2':<3}{'S4':<3}{'S4S2S1':<8}{'Pos.':<5}{'Corregida':<11}{'Datos':<7}OK")
for pos in range(1, 8):
    rx = invertir(codigo, pos)
    s1, s2, s4 = sindrome_bits(rx)
    nibble, sind = decodificar_hamming_7_4(rx)
    corregida = invertir(rx, sind) if sind else rx
    print(f"{pos:<4}{rx:<10}{s1:<3}{s2:<3}{s4:<3}{s4}{s2}{s1:<5}{sind:<5}{corregida:<11}{nibble:<7}{nibble == datos}")
    assert nibble == datos and corregida == codigo

nibble, sind = decodificar_hamming_7_4(codigo)
print(f"\n   Sin error: sindrome {sind:03b} -> datos {nibble}")

print("\n3. DOS ERRORES EN EL MISMO BLOQUE (posiciones 1 y 2)")
rx2 = invertir(invertir(codigo, 1), 2)
nibble, sind = decodificar_hamming_7_4(rx2)
corregida = invertir(rx2, sind)
print(f"   Original {codigo} | recibida {rx2} | sindrome {sind:03b} (senala la posicion {sind})")
print(f"   Tras 'corregir': {corregida} | datos {nibble} | recupera el original: {nibble == datos}")
print("   Conclusion: Hamming (7,4) corrige UN error por bloque; con dos puede 'corregir' mal sin avisar.")
