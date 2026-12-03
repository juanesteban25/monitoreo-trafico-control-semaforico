# ==========================================================
# TRAMA DE 16 BITS Y MECANISMOS M0..M4 (modulo base del proyecto)
# Trama (MSB primero): X(2) | emisor(4) | valor(6) | secuencia(4)
# ==========================================================
import csv

ARCHIVO_CSV = "datos_trafico.csv"
MAPA_X = {"bajo": "00", "medio": "01", "alto": "10"}  # 11 = reservado
GENERADOR_BITS = "100000111"  # g(x) = x^8 + x^2 + x + 1
POLINOMIO_CRC8 = 0x07  # los 8 bits bajos de g(x)
LONGITUDES = {"M0": 16, "M1": 18, "M2": 24, "M3": 28, "M4": 42}


def _obtener_valor(fila: dict, posibles_claves: list[str], defecto):
    for clave in posibles_claves:
        if clave in fila and fila[clave] is not None and str(fila[clave]).strip() != "":
            return str(fila[clave]).strip()
    return defecto


# ---------------------------------------------------------- Trama
def empaquetar_16bits(id_interseccion: int, estado_x: str, secuencia: int, vehiculos: int) -> str:
    """X(2) | emisor(4) | valor(6) | secuencia(4). La decision Y NO va en la trama."""
    estado = estado_x.strip().lower()
    if estado not in MAPA_X:
        raise ValueError(f"Estado X no valido: {estado_x}")
    if not 0 <= int(id_interseccion) <= 15:
        raise ValueError(f"Emisor fuera de 0-15: {id_interseccion}")
    if not 0 <= int(vehiculos) <= 63:
        raise ValueError(f"vehiculos_cola fuera de 0-63: {vehiculos}")
    seq = int(secuencia) % 16  # contador ciclico de 4 bits (0-15)
    trama = f"{MAPA_X[estado]}{int(id_interseccion):04b}{int(vehiculos):06b}{seq:04b}"
    assert len(trama) == 16
    return trama


def desempaquetar_16bits(trama: str) -> dict:
    if len(trama) != 16 or any(c not in "01" for c in trama):
        raise ValueError("La trama debe ser una cadena binaria de 16 bits.")
    return {
        "codigo_x": trama[0:2],
        "id_interseccion": int(trama[2:6], 2),
        "vehiculos": int(trama[6:12], 2),
        "secuencia": int(trama[12:16], 2),
    }


def cargar_registros(ruta_csv: str = ARCHIVO_CSV) -> list[dict]:
    with open(ruta_csv, "r", encoding="utf-8-sig") as archivo:
        registros = list(csv.DictReader(archivo))
    if not registros:
        raise ValueError(f"No hay registros en {ruta_csv}.")
    return registros


def fila_a_trama(fila: dict, idx: int = 0) -> str:
    return empaquetar_16bits(
        id_interseccion=int(_obtener_valor(fila, ["interseccion_id", "id_interseccion", "id"], 1)),
        estado_x=_obtener_valor(fila, ["estado_X", "estado_x"], "bajo"),
        secuencia=int(_obtener_valor(fila, ["secuencia", "seq"], idx)),
        vehiculos=int(_obtener_valor(fila, ["vehiculos_cola", "vehiculos"], 0)),
    )


def buscar_registro(registros: list[dict], registro_id: str) -> dict:
    """Devuelve la fila con ese registro_id (p. ej. '247')."""
    for fila in registros:
        if str(fila["registro_id"]).strip() == str(registro_id):
            return fila
    raise KeyError(f"No existe el registro {registro_id}")


# ---------------------------------------------------------- Paridad
def paridad_par_bit(bits: str) -> str:
    return "0" if bits.count("1") % 2 == 0 else "1"


def paridad_por_byte(trama16: str) -> str:
    """M1: un bit de paridad par por cada byte (2 bits en total)."""
    return paridad_par_bit(trama16[:8]) + paridad_par_bit(trama16[8:16])


# ---------------------------------------------------------- CRC-8
def calcular_crc8(bits: str, poly: int = POLINOMIO_CRC8) -> str:
    """Resto de m(x)*x^8 / g(x). Registro inicial 0, sin reflexion, sin XOR final."""
    crc = 0
    for bit_char in bits:
        msb = (crc >> 7) & 1
        crc = ((crc << 1) & 0xFF) | int(bit_char)
        if msb:
            crc ^= poly
    for _ in range(8):  # relleno de 8 ceros
        msb = (crc >> 7) & 1
        crc = (crc << 1) & 0xFF
        if msb:
            crc ^= poly
    return f"{crc:08b}"


def division_crc_pasos(trama16: str) -> str:
    """Imprime la division polinomica modulo 2 paso a paso. Retorna el resto."""
    g = GENERADOR_BITS
    dividendo = list(trama16 + "0" * 8)
    print(f"Dividendo m(x)x^8 : {trama16}{'0' * 8}")
    print(f"Generador g(x)    : {g}\n")
    for i in range(len(trama16)):
        if dividendo[i] == "1":
            seg = "".join(dividendo[i: i + 9])
            res = "".join("0" if a == b else "1" for a, b in zip(seg, g))
            print(" " * i + seg + "   (XOR)")
            print(" " * i + g)
            print(" " * i + "-" * 9)
            dividendo[i: i + 9] = list(res)
            print(" " * i + res + f"  -> {''.join(dividendo)}\n")
    resto = "".join(dividendo[-8:])
    print(f"Resto r(x) = {resto}")
    return resto


# ---------------------------------------------------------- Hamming (7,4)
def codificar_hamming_7_4(nibble: str) -> str:
    """Orden (P1, P2, D1, P4, D2, D3, D4), paridad par."""
    if len(nibble) != 4 or any(c not in "01" for c in nibble):
        raise ValueError(f"Se esperaba un bloque de 4 bits: {nibble}")
    d1, d2, d3, d4 = (int(c) for c in nibble)
    p1 = d1 ^ d2 ^ d4  # posiciones 1,3,5,7
    p2 = d1 ^ d3 ^ d4  # posiciones 2,3,6,7
    p4 = d2 ^ d3 ^ d4  # posiciones 4,5,6,7
    return f"{p1}{p2}{d1}{p4}{d2}{d3}{d4}"


def decodificar_hamming_7_4(bloque7: str) -> tuple[str, int]:
    """Retorna (nibble_corregido, sindrome S4S2S1 como entero 0-7)."""
    if len(bloque7) != 7 or any(c not in "01" for c in bloque7):
        raise ValueError(f"Se esperaba un bloque de 7 bits: {bloque7}")
    b = [int(c) for c in bloque7]
    s1 = b[0] ^ b[2] ^ b[4] ^ b[6]
    s2 = b[1] ^ b[2] ^ b[5] ^ b[6]
    s4 = b[3] ^ b[4] ^ b[5] ^ b[6]
    sindrome = s1 + (s2 << 1) + (s4 << 2)
    if sindrome != 0:
        b[sindrome - 1] ^= 1  # corrige la posicion senalada (1..7)
    return f"{b[2]}{b[4]}{b[5]}{b[6]}", sindrome


# ---------------------------------------------------------- Mecanismos
def codificar_mensaje(trama16: str, mecanismo: str) -> str:
    if len(trama16) != 16:
        raise ValueError("trama16 debe tener 16 bits.")
    mec = mecanismo.strip().upper()
    if mec == "M0":
        return trama16
    if mec == "M1":
        return trama16 + paridad_por_byte(trama16)  # 18 bits
    if mec == "M2":
        return trama16 + calcular_crc8(trama16)  # 24 bits
    if mec == "M3":
        return "".join(codificar_hamming_7_4(trama16[i: i + 4]) for i in range(0, 16, 4))  # 28
    if mec == "M4":
        t24 = trama16 + calcular_crc8(trama16)
        return "".join(codificar_hamming_7_4(t24[i: i + 4]) for i in range(0, 24, 4))  # 42
    raise ValueError(f"Mecanismo no soportado: {mecanismo}")


def main() -> None:
    registros = cargar_registros()
    print("TRAMA DE 16 BITS Y MECANISMOS M0..M4")
    print("=" * 62)
    print("Estructura: X(2) | emisor(4) | valor(6) | secuencia(4)")

    for id_reg in ("247", "169", "80"):
        fila = buscar_registro(registros, id_reg)
        trama = fila_a_trama(fila)
        print(f"\nRegistro {fila['registro_id']} | X={fila['estado_X']} | Y={fila['decision_Y']} "
              f"| cola={fila['vehiculos_cola']} | seq={fila['secuencia']}")
        print(f"Trama 16 bits : {trama}")
        for mec in LONGITUDES:
            cod = codificar_mensaje(trama, mec)
            assert len(cod) == LONGITUDES[mec]
            print(f"  {mec} ({len(cod):2d} bits): {cod}")

    print("\n" + "=" * 62)
    print("DIVISION CRC DEL REGISTRO 247")
    print("=" * 62)
    trama247 = fila_a_trama(buscar_registro(registros, "247"))
    resto = division_crc_pasos(trama247)
    assert resto == calcular_crc8(trama247)
    print(f"Palabra enviada (24 bits): {trama247}{resto}")


if __name__ == "__main__":
    main()
