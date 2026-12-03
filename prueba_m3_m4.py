# M3 y M4 con el registro 247: codificacion, ida y vuelta con trama intacta y alterada
from codificacion_16bits import (ARCHIVO_CSV, LONGITUDES, buscar_registro, calcular_crc8, cargar_registros,
                                 codificar_hamming_7_4, codificar_mensaje, fila_a_trama)
from simulador_canal import recibir_y_evaluar


def invertir(bits: str, posicion_1_based: int) -> str:
    b = list(bits)
    i = posicion_1_based - 1
    b[i] = "1" if b[i] == "0" else "0"
    return "".join(b)


fila = buscar_registro(cargar_registros(ARCHIVO_CSV), "247")
trama = fila_a_trama(fila)
print("REGISTRO 247 | trama original:", trama, f"({len(trama)} bits)")

bloques3 = [trama[i:i + 4] for i in range(0, 16, 4)]
m3 = codificar_mensaje(trama, "M3")
print("\nM3 - HAMMING (7,4)")
print("  Bloques de 4 bits :", bloques3)
print("  Bloques de 7 bits :", [codificar_hamming_7_4(b) for b in bloques3])
print(f"  Palabra M3        : {m3} ({len(m3)} bits)")

crc = calcular_crc8(trama)
t24 = trama + crc
bloques4 = [t24[i:i + 4] for i in range(0, 24, 4)]
m4 = codificar_mensaje(trama, "M4")
print("\nM4 - CRC-8 + HAMMING (7,4)")
print("  CRC-8             :", crc, "| trama + CRC:", t24)
print("  Bloques de 4 bits :", bloques4)
print("  Bloques de 7 bits :", [codificar_hamming_7_4(b) for b in bloques4])
print(f"  Palabra M4        : {m4} ({len(m4)} bits)")

assert len(m3) == LONGITUDES["M3"] and len(m4) == LONGITUDES["M4"]

print("\nIDA Y VUELTA")
print(f"{"Caso":<37}{'Mec':<5}{'Aceptada':<10}{'Sindromes':<11}{'Exacta'}")
casos = [("Intacta", None), ("1 bit alterado (pos. 3)", [3]),
         ("2 bits en el mismo bloque (1,2)", [1, 2]), ("2 bits en bloques distintos (3,10)", [3, 10])]
for nombre, pos in casos:
    for mec, cod in (("M3", m3), ("M4", m4)):
        rx = cod
        for p in pos or []:
            rx = invertir(rx, p)
        r = recibir_y_evaluar(trama, mec, rx)
        print(f"{nombre:<37}{mec:<5}{str(r['aceptada']):<10}{r['bloques_con_sindrome']:<11}{r['recuperacion_exacta']}")
print("\nM4 decodifica Hamming y DESPUES comprueba el CRC: si Hamming 'corrige' mal, el CRC lo rechaza.")
