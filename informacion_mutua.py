import csv
import math

ARCHIVO_CSV = "datos_trafico.csv"
ESTADOS_X = ["bajo", "medio", "alto"]
DECISIONES_Y = ["estandar", "extendido"]


def log2_seguro(valor: float) -> float:
    return math.log2(valor) if valor > 0 else 0.0


def entropia_distribucion(probs: list[float]) -> float:
    return -sum(p * log2_seguro(p) for p in probs if p > 0)


def main() -> None:
    registros = []
    with open(ARCHIVO_CSV, "r", encoding="utf-8") as archivo:
        lector = csv.DictReader(archivo)
        for fila in lector:
            registros.append(fila)

    total = len(registros)
    if total == 0:
        raise ValueError("El archivo datos_trafico.csv está vacío.")

    conteo_x = {x: 0 for x in ESTADOS_X}
    conteo_y = {y: 0 for y in DECISIONES_Y}
    conteo_xy = {x: {y: 0 for y in DECISIONES_Y} for x in ESTADOS_X}

    for reg in registros:
        x = reg["estado_X"]
        y = reg["decision_Y"]
        conteo_x[x] += 1
        conteo_y[y] += 1
        conteo_xy[x][y] += 1

    prob_x = {x: conteo_x[x] / total for x in ESTADOS_X}
    prob_y = {y: conteo_y[y] / total for y in DECISIONES_Y}
    prob_xy = {
        x: {y: conteo_xy[x][y] / total for y in DECISIONES_Y}
        for x in ESTADOS_X
    }

    h_x = entropia_distribucion([prob_x[x] for x in ESTADOS_X])
    h_y = entropia_distribucion([prob_y[y] for y in DECISIONES_Y])

    # Entropía conjunta H(X, Y)
    h_xy = -sum(
        prob_xy[x][y] * log2_seguro(prob_xy[x][y])
        for x in ESTADOS_X
        for y in DECISIONES_Y
        if prob_xy[x][y] > 0
    )

    # Entropía condicionada H(X | Y) = sum_y P(Y=y) * H(X | Y=y)
    h_x_dado_y = 0.0
    for y in DECISIONES_Y:
        py = prob_y[y]
        if py > 0:
            cond_probs = [prob_xy[x][y] / py for x in ESTADOS_X]
            h_x_dado_y += py * entropia_distribucion(cond_probs)

    # Entropía condicionada H(Y | X) = sum_x P(X=x) * H(Y | X=x)
    h_y_dado_x = 0.0
    for x in ESTADOS_X:
        px = prob_x[x]
        if px > 0:
            cond_probs_y = [prob_xy[x][y] / px for y in DECISIONES_Y]
            h_y_dado_x += px * entropia_distribucion(cond_probs_y)

    # Información mutua I(X; Y) = H(X) - H(X | Y)
    info_mutua = h_x - h_x_dado_y

    # Verificación de la ley de entropías totales
    h_xy_via_x = h_x + h_y_dado_x
    h_xy_via_y = h_y + h_x_dado_y

    print("FASE 6 - ENTROPÍA CONDICIONADA, CONJUNTA E INFORMACIÓN MUTUA")
    print("=" * 62)
    print(f"Total de registros analizados : {total}")
    print(f"H(X)                          : {h_x:.4f} bits")
    print(f"H(Y)                          : {h_y:.4f} bits")
    print(f"H(X, Y)                       : {h_xy:.4f} bits")
    print(f"H(X | Y)                      : {h_x_dado_y:.4f} bits")
    print(f"H(Y | X)                      : {h_y_dado_x:.4f} bits")
    print(f"I(X; Y) = H(X) - H(X | Y)     : {info_mutua:.4f} bits")
    print("-" * 62)
    print(f"Verificación H(X) + H(Y | X)  : {h_xy_via_x:.4f} bits")
    print(f"Verificación H(Y) + H(X | Y)  : {h_xy_via_y:.4f} bits")


if __name__ == "__main__":
    main()