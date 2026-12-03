# CRC-8 g(x)=x^8+x^2+x+1 (100000111): division manual, receptor y barrido de errores
from itertools import combinations

from codificacion_16bits import (ARCHIVO_CSV, buscar_registro, calcular_crc8, cargar_registros,
                                 division_crc_pasos, fila_a_trama)


def calcular_crc8_de_palabra(palabra24: str) -> str:
    """Resto de la division de la palabra recibida (sin anadir ceros) entre g(x)."""
    g = [int(c) for c in "100000111"]
    bits = [int(c) for c in palabra24]
    for i in range(len(bits) - 8):
        if bits[i]:
            for j in range(9):
                bits[i + j] ^= g[j]
    return "".join(map(str, bits[-8:]))


def invertir(bits: str, posiciones: list[int]) -> str:
    b = list(bits)
    for p in posiciones:
        b[p] = "1" if b[p] == "0" else "0"
    return "".join(b)


trama = fila_a_trama(buscar_registro(cargar_registros(ARCHIVO_CSV), "247"))
print("1. SUMA EN GF(2) (XOR) Y POLINOMIOS")
a, b = "10110", "01101"
suma = "".join("0" if x == y else "1" for x, y in zip(a, b))
print(f"   {a} (x^4+x^2+x) XOR {b} (x^3+x^2+1) = {suma} (x^4+x^3+x+1)")

print("\n2. DIVISION MODULO 2 DEL REGISTRO 247")
resto = division_crc_pasos(trama)
assert resto == calcular_crc8(trama) == "00100010"
palabra = trama + resto
print(f"\n   Palabra M2 (24 bits): {palabra}")

print("\n3. RECEPTOR")
r0 = calcular_crc8_de_palabra(palabra)
print(f"   Palabra intacta -> resto {r0} -> {'ACEPTADA' if r0 == '0' * 8 else 'RECHAZADA'}")
assert r0 == "0" * 8
rx = invertir(palabra, [23])
r1 = calcular_crc8_de_palabra(rx)
print(f"   Ultimo bit alterado -> resto {r1} -> {'ACEPTADA' if r1 == '0' * 8 else 'ERROR DETECTADO'}")

print("\n4. BARRIDO EXHAUSTIVO SOBRE LA PALABRA DE 24 BITS (registro 247)")
print(f"{'Patron':<22}{'Casos':>7}{'Detectados':>12}{'No detectados':>15}")
barrido = [("1 bit", [[i] for i in range(24)]),
           ("2 bits (cualquiera)", [list(c) for c in combinations(range(24), 2)])]
for largo in (3, 4, 5):
    barrido.append((f"rafaga de {largo} bits", [list(range(i, i + largo)) for i in range(24 - largo + 1)]))
for nombre, casos in barrido:
    det = sum(calcular_crc8_de_palabra(invertir(palabra, c)) != "0" * 8 for c in casos)
    print(f"{nombre:<22}{len(casos):>7}{det:>12}{len(casos) - det:>15}")
print("\nResultado de un conjunto finito de patrones: NO es una garantia universal para cualquier error.")
