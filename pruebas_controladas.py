# ESCENARIOS CONTROLADOS M0..M4 (registro 247)
# Las alteraciones se definen sobre bits de CARGA UTIL (1..16, MSB primero) y se traducen a la
# posicion real de cada palabra codificada. Asi el mismo "error logico" es comparable entre
# mecanismos de distinta longitud. Se publican ambas posiciones (carga util y codificada).
import csv

from codificacion_16bits import (ARCHIVO_CSV, LONGITUDES, buscar_registro, cargar_registros,
                                 codificar_mensaje, fila_a_trama)
from simulador_canal import MECANISMOS, recibir_y_evaluar

ARCHIVO_SALIDA_CSV = "resultados_escenarios_controlados.csv"

# (nombre, bits de carga util alterados, contando desde 1)
ESCENARIOS = [
    ("Sin error", []),
    ("1 bit en campo estado (bit 1)", [1]),
    ("1 bit en campo valor/cola (bit 9)", [9]),
    ("2 bits mismo bloque (bits 1 y 2)", [1, 2]),
    ("Rafaga de 3 bits (bits 1-3)", [1, 2, 3]),
    ("Rafaga de 5 bits (bits 6-10)", [6, 7, 8, 9, 10]),
]


def posicion_codificada(bit_util: int, mecanismo: str) -> int:
    """Bit de carga util (1..16) -> posicion (1..n) en la palabra codificada."""
    k = bit_util - 1
    if mecanismo in ("M0", "M1", "M2"):
        return k + 1  # los datos van primero
    # M3/M4: bloques de 7 con datos en las posiciones 3,5,6,7 de cada bloque
    return 7 * (k // 4) + [3, 5, 6, 7][k % 4]


def invertir(bits: str, posiciones_1: list[int]) -> str:
    b = list(bits)
    for p in posiciones_1:
        if not 1 <= p <= len(b):
            raise ValueError(f"Posicion fuera de rango: {p}")
        b[p - 1] = "1" if b[p - 1] == "0" else "0"
    return "".join(b)


def clasificar(alteraciones: int, r: dict) -> str:
    if alteraciones == 0:
        return "Sin error"
    if not r["aceptada"]:
        return "Detectada: descartada"
    if r["recuperacion_exacta"]:
        return "Corregida: exacta" if r["bloques_con_sindrome"] else "Aceptada: datos intactos"
    return "NO detectada: residual (miscorreccion)" if r["bloques_con_sindrome"] else "NO detectada: residual"


def ejecutar() -> list[dict]:
    fila = buscar_registro(cargar_registros(ARCHIVO_CSV), "247")
    trama = fila_a_trama(fila)
    print("\nPRUEBAS CONTROLADAS | registro 247 | trama:", trama)
    print("Posiciones contadas desde 1. 'util' = bit de carga util; 'cod' = posicion en la palabra codificada.")
    print("=" * 126)
    print(f"{'Escenario':<36}{'Mec':<5}{"util":<18}{"cod":<26}{'Acept.':<8}{'Exacta':<8}Resultado")
    print("-" * 126)
    filas = []
    for nombre, bits_util in ESCENARIOS:
        for mec in MECANISMOS:
            cod = codificar_mensaje(trama, mec)
            assert len(cod) == LONGITUDES[mec]
            pos_cod = [posicion_codificada(b, mec) for b in bits_util]
            rx = invertir(cod, pos_cod)
            r = recibir_y_evaluar(trama, mec, rx)
            res = clasificar(len(bits_util), r)
            print(f"{nombre:<36}{mec:<5}{str(bits_util):<18}{str(pos_cod):<26}{str(r['aceptada']):<8}"
                  f"{str(r['recuperacion_exacta']):<8}{res}")
            filas.append({
                "escenario": nombre, "mecanismo": mec, "trama_original_16": trama, "palabra_enviada": cod,
                "palabra_recibida": rx, "posiciones_util": " ".join(map(str, bits_util)),
                "posiciones_codificadas": " ".join(map(str, pos_cod)), "alteraciones": len(bits_util),
                "aceptada": r["aceptada"], "bloques_con_sindrome": r["bloques_con_sindrome"],
                "recuperacion_exacta": r["recuperacion_exacta"], "resultado": res,
            })
        print("-" * 126)
    return filas


def main() -> None:
    filas = ejecutar()
    with open(ARCHIVO_SALIDA_CSV, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)
    print("Guardado:", ARCHIVO_SALIDA_CSV)


if __name__ == "__main__":
    main()
