# M1: paridad par POR BYTE (16 bits + 2 = 18 bits)
import random

from codificacion_16bits import (ARCHIVO_CSV, LONGITUDES, buscar_registro, cargar_registros, fila_a_trama,
                                 paridad_par_bit, paridad_por_byte)

SEMILLA = 42
TASAS_BER = [0.001, 0.01, 0.03, 0.05]
TRANSMISIONES = 1000


def agregar_paridad(trama16: str) -> str:
    return trama16 + paridad_por_byte(trama16)


def verificar_paridad(p18: str) -> tuple[bool, bool]:
    return paridad_par_bit(p18[0:8]) == p18[16], paridad_par_bit(p18[8:16]) == p18[17]


def invertir_bits(bits: str, posiciones: list[int]) -> str:
    b = list(bits)
    for p in posiciones:
        b[p] = "1" if b[p] == "0" else "0"
    return "".join(b)


def mostrar_prueba(titulo: str, original: str, posiciones: list[int]) -> None:
    rx = invertir_bits(original, posiciones)
    ok1, ok2 = verificar_paridad(rx)
    pos1 = [p + 1 for p in posiciones]  # el informe numera desde 1
    print(f"\n{titulo}\n  Enviado : {original}\n  Recibido: {rx}   (posiciones alteradas {pos1})")
    print(f"  Byte 1 correcto: {ok1} | Byte 2 correcto: {ok2}")
    if not posiciones:
        print("  Resultado: SIN ERROR")
    elif not (ok1 and ok2):
        print("  Resultado: ERROR DETECTADO")
    else:
        print("  Resultado: ERROR NO DETECTADO (pasa la paridad)")


def main() -> None:
    print("=" * 62 + "\nDETECCION MEDIANTE PARIDAD PAR (POR BYTE)\n" + "=" * 62)
    byte = "10110010"
    print(f"\n1. UN BYTE: {byte} ({byte.count('1')} unos) -> paridad {paridad_par_bit(byte)} -> {byte + paridad_par_bit(byte)}")

    registros = cargar_registros(ARCHIVO_CSV)
    print("\n2. TRES EVENTOS DE ESTADOS DIFERENTES")
    print("-" * 62)
    for id_reg in ("80", "169", "247"):  # bajo, medio, alto
        fila = buscar_registro(registros, id_reg)
        t = fila_a_trama(fila)
        b1, b2 = t[:8], t[8:]
        print(f"Registro {id_reg} | X={fila['estado_X']}")
        print(f"  Campos : {t[0:2]} | {t[2:6]} | {t[6:12]} | {t[12:16]}")
        print(f"  Byte 1 : {b1} ({b1.count('1')} unos) -> P1 = {paridad_par_bit(b1)}")
        print(f"  Byte 2 : {b2} ({b2.count('1')} unos) -> P2 = {paridad_par_bit(b2)}")
        print(f"  Palabra de 18 bits: {agregar_paridad(t)}\n" + "-" * 62)

    base = agregar_paridad(fila_a_trama(buscar_registro(registros, "247")))
    print("\n3. PRUEBAS CONTROLADAS (registro 247)")
    mostrar_prueba("a) Sin error", base, [])
    mostrar_prueba("b) Un bit alterado (byte 1, posicion 4)", base, [3])
    mostrar_prueba("c) Dos bits en el MISMO byte (posiciones 4 y 6)", base, [3, 5])
    mostrar_prueba("d) Dos bits en bytes DISTINTOS (posiciones 4 y 12)", base, [3, 11])
    mostrar_prueba("e) Error en un bit de paridad (posicion 17)", base, [16])

    print("\n4. PARAMETROS DE M0 Y M1")
    print(f"{'Mec':<5}{'k':<5}{'n':<5}{'n-k':<6}{'R=k/n':<9}Sobrecarga")
    for mec in ("M0", "M1"):
        n = LONGITUDES[mec]
        print(f"{mec:<5}{16:<5}{n:<5}{n - 16:<6}{16 / n:<9.3f}{100 * (n - 16) / 16:.2f} %")

    tramas = [fila_a_trama(f, i) for i, f in enumerate(registros)]
    print(f"\n5. EXPERIMENTO: {TRANSMISIONES} transmisiones por BER (se reciclan los {len(tramas)} registros), semilla {SEMILLA}")
    print("   Es un experimento propio de M1 (rng independiente); la tabla comparativa M0-M4 sale de simulador_canal.py")
    print("-" * 62)
    print(f"{'BER':<8}{'Con ruido':<11}{'Detectadas':<12}{'No detect.':<12}% detecc.")
    for ber in TASAS_BER:
        rng = random.Random(SEMILLA)
        con_ruido = detectadas = 0
        for n in range(TRANSMISIONES):
            p18 = agregar_paridad(tramas[n % len(tramas)])
            rx = "".join(("1" if c == "0" else "0") if rng.random() < ber else c for c in p18)
            if rx != p18:
                con_ruido += 1
                detectadas += not all(verificar_paridad(rx))
        pct = detectadas / con_ruido * 100 if con_ruido else float("nan")
        print(f"{ber:<8}{con_ruido:<11}{detectadas:<12}{con_ruido - detectadas:<12}{pct:.2f} %")
    print("=" * 62 + "\nLa paridad detecta un numero IMPAR de errores por byte; no localiza ni corrige.")


if __name__ == "__main__":
    main()
