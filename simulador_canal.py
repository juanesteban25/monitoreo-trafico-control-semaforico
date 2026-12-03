# ==========================================================
# SIMULACION DEL CANAL: M0..M4 con politica de recepcion explicita
# - Ruido comparable: cada transmision n usa el MISMO vector de numeros
#   aleatorios para los cinco mecanismos (el bit i se invierte si u[i] < BER;
#   cada mecanismo usa los primeros n bits de su palabra).
# - Clasificacion mutuamente excluyente: exactas + descartes + residuales = total
# ==========================================================
import csv
import random

from codificacion_16bits import (
    ARCHIVO_CSV, LONGITUDES, calcular_crc8, cargar_registros, codificar_mensaje,
    decodificar_hamming_7_4, fila_a_trama, paridad_par_bit,
)

SEMILLA_SIMULACION = 42
TRANSMISIONES_POR_COMBINACION = 1000
TASAS_BER = [0.0, 0.001, 0.01, 0.03, 0.05]
MECANISMOS = ["M0", "M1", "M2", "M3", "M4"]
N_MAX = max(LONGITUDES.values())  # 42 bits

ARCHIVO_RESULTADOS = "resultados_simulacion.csv"
FIG_EXACTAS = "fig_exactas_vs_ber.png"
FIG_RESIDUALES = "fig_residuales_vs_ber.png"
FIG_COSTO = "fig_costo_bits.png"


# ---------------------------------------------------------- 1. Canal
def vector_ruido(ber: float, n_tx: int) -> list[float]:
    """Numeros u[0..41] reproducibles para (semilla, BER, transmision)."""
    rng = random.Random(f"{SEMILLA_SIMULACION}-{ber}-{n_tx}")
    return [rng.random() for _ in range(N_MAX)]


def aplicar_ruido(bits: str, u: list[float], ber: float) -> tuple[str, int]:
    """Invierte el bit i si u[i] < BER. Retorna (bits_recibidos, bits_alterados)."""
    if not 0 <= ber <= 1:
        raise ValueError("La tasa BER debe estar entre 0 y 1.")
    salida, alterados = [], 0
    for bit, ui in zip(bits, u):
        if ui < ber:
            salida.append("1" if bit == "0" else "0")
            alterados += 1
        else:
            salida.append(bit)
    return "".join(salida), alterados


# ---------------------------------------------------------- 2. Tramas base
def cargar_tramas_base(ruta_csv: str = ARCHIVO_CSV) -> list[str]:
    return [fila_a_trama(fila, idx) for idx, fila in enumerate(cargar_registros(ruta_csv))]


# ---------------------------------------------------------- 3. Receptor
def recibir_y_evaluar(trama16_original: str, mecanismo: str, trama_recibida: str) -> dict:
    """
    Politica de recepcion:
      M0 y M3 aceptan siempre (M3 corrige con Hamming pero no puede verificar).
      M1 acepta si ambas paridades cuadran. M2 acepta si el CRC cuadra.
      M4 decodifica Hamming y DESPUES acepta solo si el CRC cuadra.
    Campos devueltos:
      aceptada            -> la trama se entrega a la aplicacion
      alerta              -> el receptor la RECHAZA (paridad/CRC fallido)
      bloques_con_sindrome-> bloques Hamming con sindrome != 0 (corregidos)
      recuperacion_exacta -> los 16 bits entregados coinciden con el original
    """
    mec = mecanismo.upper()
    if len(trama16_original) != 16:
        raise ValueError("La trama original debe tener 16 bits.")
    if mec not in LONGITUDES:
        raise ValueError(f"Mecanismo no soportado: {mecanismo}")
    if len(trama_recibida) != LONGITUDES[mec]:
        raise ValueError(f"{mec}: se esperaban {LONGITUDES[mec]} bits y llegaron {len(trama_recibida)}.")

    alerta, bloques = False, 0
    if mec == "M0":
        datos = trama_recibida
    elif mec == "M1":
        datos = trama_recibida[:16]
        alerta = (paridad_par_bit(datos[:8]) != trama_recibida[16]
                  or paridad_par_bit(datos[8:]) != trama_recibida[17])
    elif mec == "M2":
        datos = trama_recibida[:16]
        alerta = calcular_crc8(datos) != trama_recibida[16:24]
    else:  # M3 y M4: primero Hamming
        nibbles = []
        for i in range(0, LONGITUDES[mec], 7):
            nibble, sindrome = decodificar_hamming_7_4(trama_recibida[i: i + 7])
            bloques += sindrome != 0
            nibbles.append(nibble)
        palabra = "".join(nibbles)
        datos = palabra[:16]
        if mec == "M4":  # despues el CRC
            alerta = calcular_crc8(datos) != palabra[16:24]

    return {
        "aceptada": not alerta,
        "alerta": alerta,
        "bloques_con_sindrome": bloques,
        "trama16_recuperada": datos,
        "recuperacion_exacta": datos == trama16_original,
    }


# ---------------------------------------------------------- 4. Simulacion
def ejecutar_simulacion() -> list[dict]:
    tramas_base = cargar_tramas_base()
    total = TRANSMISIONES_POR_COMBINACION
    resumen = []

    for ber in TASAS_BER:
        vectores = [vector_ruido(ber, n) for n in range(total)]  # compartidos por M0..M4
        for mec in MECANISMOS:
            n_bits = LONGITUDES[mec]
            corruptas = detectadas = exactas = descartes = residuales = tras_error = 0

            for n in range(total):
                trama16 = tramas_base[n % len(tramas_base)]
                rx, flips = aplicar_ruido(codificar_mensaje(trama16, mec), vectores[n], ber)
                r = recibir_y_evaluar(trama16, mec, rx)

                corrupta = flips > 0
                corruptas += corrupta
                if corrupta and (r["alerta"] or r["bloques_con_sindrome"] > 0):
                    detectadas += 1  # el receptor "noto" algo (rechazo o sindrome)

                if not r["aceptada"]:
                    descartes += 1
                elif r["recuperacion_exacta"]:
                    exactas += 1
                    tras_error += corrupta  # alterada y entregada exacta (corregida)
                else:
                    residuales += 1  # aceptada pero incorrecta = corrupcion NO detectada

            assert exactas + descartes + residuales == total
            resumen.append({
                "semilla": SEMILLA_SIMULACION, "mecanismo": mec, "ber": ber,
                "transmisiones": total, "bits_por_trama": n_bits,
                "redundancia_bits": n_bits - 16, "bits_enviados": n_bits * total,
                "corruptas": corruptas, "detectadas": detectadas,
                "tasa_deteccion_pct": round(detectadas / corruptas * 100, 2) if corruptas else "N/A",
                "exactas": exactas, "tasa_exacta_pct": round(exactas / total * 100, 2),
                "exactas_tras_error": tras_error,
                "descartes": descartes, "tasa_descarte_pct": round(descartes / total * 100, 2),
                "residuales": residuales, "tasa_residual_pct": round(residuales / total * 100, 2),
            })
    return resumen


# ---------------------------------------------------------- 5. Salidas
def guardar_csv(filas: list[dict], ruta: str = ARCHIVO_RESULTADOS) -> None:
    with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)


def generar_graficas(filas: list[dict]) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    estilos = {"M0": ("o", "-"), "M1": ("s", "-"), "M2": ("^", "-"), "M3": ("D", "--"), "M4": ("x", ":")}
    etiquetas = [str(b) for b in TASAS_BER]
    xs = range(len(TASAS_BER))  # eje categorico: separa 0 y 0,001

    for campo, titulo, ylabel, ruta in (
        ("tasa_exacta_pct", "Recuperacion exacta (entregada y correcta) frente a BER",
         "Tramas exactas (%)", FIG_EXACTAS),
        ("tasa_residual_pct", "Errores residuales (aceptada pero incorrecta) frente a BER",
         "Tramas residuales (%)", FIG_RESIDUALES),
    ):
        fig, ax = plt.subplots(figsize=(8, 5))
        for mec in MECANISMOS:
            ys = [r[campo] for r in filas if r["mecanismo"] == mec]
            marcador, linea = estilos[mec]
            ax.plot(xs, ys, marker=marcador, linestyle=linea, label=mec)
        ax.set_xticks(list(xs)); ax.set_xticklabels(etiquetas)
        ax.set_xlabel("Tasa de error de bit (BER)"); ax.set_ylabel(ylabel)
        ax.set_title(titulo + f"\n(semilla {SEMILLA_SIMULACION}, {TRANSMISIONES_POR_COMBINACION} tramas por punto)",
                     fontsize=10)
        ax.grid(True, linestyle="--", alpha=0.5); ax.legend()
        fig.tight_layout(); fig.savefig(ruta, dpi=200); plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 5))
    bits = [LONGITUDES[m] for m in MECANISMOS]
    barras = ax.bar(MECANISMOS, bits)
    for b, v in zip(barras, bits):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.6, f"{v} bits", ha="center", fontsize=9)
    ax.set_ylim(0, max(bits) + 8); ax.set_xlabel("Mecanismo"); ax.set_ylabel("Bits transmitidos por trama")
    ax.set_title("Costo en bits por mecanismo (carga util de 16 bits)", fontsize=10)
    ax.grid(True, axis="y", linestyle="--", alpha=0.5)
    fig.tight_layout(); fig.savefig(FIG_COSTO, dpi=200); plt.close(fig)


def mostrar_resultados(filas: list[dict]) -> None:
    print("\n" + "=" * 104)
    print("SIMULACION DEL CANAL | semilla", SEMILLA_SIMULACION, "|", TRANSMISIONES_POR_COMBINACION,
          "transmisiones por mecanismo y BER")
    print("=" * 104)
    print(f"{'MEC':<5}{'BER':<8}{'n':<4}{'CORRUP':<8}{'DETECT':<8}{'%DET':<8}"
          f"{'EXACTAS':<9}{'DESCART':<9}{'RESID':<7}{'BITS ENV':<9}")
    print("-" * 104)
    for r in filas:
        print(f"{r['mecanismo']:<5}{r['ber']:<8}{r['bits_por_trama']:<4}{r['corruptas']:<8}{r['detectadas']:<8}"
              f"{str(r['tasa_deteccion_pct']):<8}{r['exactas']:<9}{r['descartes']:<9}{r['residuales']:<7}"
              f"{r['bits_enviados']:<9}")
    print("=" * 104)
    print("Archivos:", ARCHIVO_RESULTADOS, FIG_EXACTAS, FIG_RESIDUALES, FIG_COSTO)


# ---------------------------------------------------------- 6. Comprobaciones
def verificar_configuracion() -> None:
    t = "1000010101000110"  # registro 247
    for mec in MECANISMOS:
        cod = codificar_mensaje(t, mec)
        assert len(cod) == LONGITUDES[mec], f"Longitud incorrecta en {mec}"
        r = recibir_y_evaluar(t, mec, cod)
        assert r["aceptada"] and r["recuperacion_exacta"], f"{mec} falla sin errores"
    # un bit alterado: M1/M2 deben rechazar; M3/M4 deben corregir
    for mec in ("M1", "M2"):
        cod = codificar_mensaje(t, mec)
        rx = cod[:3] + ("1" if cod[3] == "0" else "0") + cod[4:]
        assert not recibir_y_evaluar(t, mec, rx)["aceptada"], f"{mec} no detecto 1 bit"
    for mec in ("M3", "M4"):
        cod = codificar_mensaje(t, mec)
        rx = cod[:2] + ("1" if cod[2] == "0" else "0") + cod[3:]
        r = recibir_y_evaluar(t, mec, rx)
        assert r["aceptada"] and r["recuperacion_exacta"], f"{mec} no corrigio 1 bit"
    print("Pruebas de integridad: CORRECTAS (longitudes 16/18/24/28/42, 0 y 1 error)")


def main() -> None:
    print("Verificando mecanismos de codificacion...")
    verificar_configuracion()
    filas = ejecutar_simulacion()
    guardar_csv(filas)
    generar_graficas(filas)
    mostrar_resultados(filas)


if __name__ == "__main__":
    main()
