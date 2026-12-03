"""Funciones comunes de teoria de la informacion (logaritmo base 2)."""
import csv
import math

ARCHIVO_CSV = "datos_trafico.csv"
ESTADOS_X = ["bajo", "medio", "alto"]
DECISIONES_Y = ["estandar", "extendido"]


def entropia(probs) -> float:
    """H = -sum p*log2(p). Los terminos con p = 0 valen 0 (limite p*log2 p -> 0)."""
    return -sum(p * math.log2(p) for p in probs if p > 0) + 0.0  # +0.0 evita "-0.0"


def informacion(p: float) -> float:
    """i(x) = -log2 p(x). No se evalua para p = 0 (evento no observado)."""
    if p <= 0:
        raise ValueError("i(x) no se define para p(x) = 0")
    return -math.log2(p) + 0.0


def cargar_xy(ruta: str = ARCHIVO_CSV) -> list[tuple[str, str]]:
    """Lee el CSV y devuelve pares (x, y) normalizados (sin espacios, minusculas)."""
    with open(ruta, "r", encoding="utf-8-sig") as f:
        filas = list(csv.DictReader(f))
    return [(r["estado_X"].strip().lower(), r["decision_Y"].strip().lower()) for r in filas]
