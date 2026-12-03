# FASE 3: informacion individual de Shannon i(x) = -log2 p(x)
import math
from collections import Counter

from entropia_lib import DECISIONES_Y, ESTADOS_X, cargar_xy, entropia, informacion

pares = cargar_xy()
total = len(pares)


def tabla(nombre: str, categorias: list[str], conteo: Counter) -> None:
    print(f"\nINFORMACION INDIVIDUAL DE {nombre}  (N = {total})")
    print("-" * 66)
    print(f"{'Evento':<12}{'Frecuencia':<12}{'p':<10}{'i (bits)':<12}{'p*i':<10}")
    filas, H = [], 0.0
    for c in categorias:
        p = conteo[c] / total
        if p > 0:                       # p = 0: no aporta termino; no se evalua log2(0)
            i = informacion(p)
            filas.append((i, c, conteo[c], p))
            H += p * i
        else:
            print(f"{c:<12}{conteo[c]:<12}{p:<10.4f}{'(no observado: sin termino)':<12}")
    for i, c, n, p in sorted(filas, reverse=True):   # de mas a menos sorpresa
        print(f"{c:<12}{n:<12}{p:<10.4f}{i:<12.4f}{p * i:<10.4f}")
    print(f"Suma de p = {sum(conteo[c] for c in categorias) / total:.4f} | H = sum p*i = {H:.4f} bits")
    assert math.isclose(H, entropia(conteo[c] / total for c in categorias))


tabla("X", ESTADOS_X, Counter(x for x, _ in pares))
tabla("Y", DECISIONES_Y, Counter(y for _, y in pares))

print("\nPROPIEDADES")
print("-" * 66)
for p in (1, 0.5, 0.25, 0.125):
    print(f"p = {p:<6} -> i = {informacion(p):.4f} bits")
print("i(x) >= 0, i = 0 si p = 1, y crece cuando p disminuye.")

# Eventos independientes: i(x, y) = i(x) + i(y) con p(x, y) = p(x) p(y)
px, py = 1 / 3, 2 / 3          # p(alto) y p(estandar) como si fueran independientes (ejemplo)
ixy, suma = informacion(px * py), informacion(px) + informacion(py)
print(f"\nIndependencia (ejemplo): p(x)=1/3, p(y)=2/3 -> i(x,y)={ixy:.4f} ; i(x)+i(y)={suma:.4f} ;"
      f" iguales: {math.isclose(ixy, suma)}")
print("Ojo: en el CSV X e Y NO son independientes (I(X;Y) > 0); este es un ejemplo con probabilidades producto.")
