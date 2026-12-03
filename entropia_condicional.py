# FASE 5: entropia condicionada, conjunta, regla de la cadena e informacion mutua
import math
from collections import Counter

from entropia_lib import DECISIONES_Y, ESTADOS_X, cargar_xy, entropia

pares = cargar_xy()
total = len(pares)
fuera = [p for p in pares if p[0] not in ESTADOS_X or p[1] not in DECISIONES_Y]
if fuera:
    raise ValueError(f"Hay {len(fuera)} registros fuera del dominio: {fuera[:3]}")

n_x = Counter(x for x, _ in pares)
n_y = Counter(y for _, y in pares)
n_xy = Counter(pares)  # claves ya normalizadas: ("bajo", "estandar"), ...

print("\n1. TABLA CONJUNTA n(x,y) y p(x,y)   (N =", total, ")")
print("-" * 64)
print(f"{'X \\ Y':<10}{'estandar':>10}{'extendido':>11}{'Total':>8}   p(x,y)")
for x in ESTADOS_X:
    ps = [n_xy[(x, y)] / total for y in DECISIONES_Y]
    print(f"{x:<10}{n_xy[(x, 'estandar')]:>10}{n_xy[(x, 'extendido')]:>11}{n_x[x]:>8}   "
          f"{ps[0]:.4f} | {ps[1]:.4f}")
print(f"{'Total':<10}{n_y['estandar']:>10}{n_y['extendido']:>11}{total:>8}")

probs_x = [n_x[x] / total for x in ESTADOS_X]
probs_y = [n_y[y] / total for y in DECISIONES_Y]
H_X, H_Y = entropia(probs_x), entropia(probs_y)

print("\n2. DISTRIBUCIONES CONDICIONALES p(x|y) Y H(X|Y=y)")
print("-" * 64)
H_X_dado_Y = 0.0
for y in DECISIONES_Y:
    if n_y[y] == 0:
        continue  # p(y) = 0: no hay distribucion condicional
    cond = [n_xy[(x, y)] / n_y[y] for x in ESTADOS_X]
    h = entropia(cond)
    H_X_dado_Y += (n_y[y] / total) * h
    detalle = "  ".join(f"p({x}|{y})={n_xy[(x, y)]}/{n_y[y]}={c:.4f}" for x, c in zip(ESTADOS_X, cond))
    print(detalle)
    print(f"   H(X|Y={y}) = {h:.6f} bits   (peso p(y) = {n_y[y] / total:.4f})")

print("\n3. H(X|Y) = sum_y p(y) H(X|Y=y)")
print(f"   H(X|Y) = {H_X_dado_Y:.6f} bits")

H_Y_dado_X = 0.0
for x in ESTADOS_X:
    if n_x[x]:
        H_Y_dado_X += (n_x[x] / total) * entropia([n_xy[(x, y)] / n_x[x] for y in DECISIONES_Y])

H_XY = entropia([n_xy[(x, y)] / total for x in ESTADOS_X for y in DECISIONES_Y])  # incluye celdas en 0

print("\n4. ENTROPIA CONJUNTA Y REGLA DE LA CADENA")
print("-" * 64)
print(f"   H(X,Y)        = {H_XY:.6f}")
print(f"   H(Y)+H(X|Y)   = {H_Y:.6f} + {H_X_dado_Y:.6f} = {H_Y + H_X_dado_Y:.6f}"
      f"   cumple: {math.isclose(H_XY, H_Y + H_X_dado_Y, abs_tol=1e-9)}")
print(f"   H(X)+H(Y|X)   = {H_X:.6f} + {H_Y_dado_X:.6f} = {H_X + H_Y_dado_X:.6f}"
      f"   cumple: {math.isclose(H_XY, H_X + H_Y_dado_X, abs_tol=1e-9)}")

I1 = H_X - H_X_dado_Y
I2 = H_X + H_Y - H_XY
I3 = H_Y - H_Y_dado_X  # = I(Y;X)
print("\n5. INFORMACION MUTUA (tres rutas)")
print("-" * 64)
print(f"   H(X) - H(X|Y)        = {I1:.6f} bits")
print(f"   H(X) + H(Y) - H(X,Y) = {I2:.6f} bits")
print(f"   H(Y) - H(Y|X)=I(Y;X) = {I3:.6f} bits")
print("   Las tres coinciden:", math.isclose(I1, I2, abs_tol=1e-9) and math.isclose(I1, I3, abs_tol=1e-9))

lim = min(H_X, H_Y)
print("\n6. CONTROLES")
print("-" * 64)
print(f"   0 <= I(X;Y) <= min(H(X),H(Y)) = {lim:.6f}: {-1e-9 <= I1 <= lim + 1e-9}")
print(f"   H(X|Y) <= H(X): {H_X_dado_Y:.6f} <= {H_X:.6f}: {H_X_dado_Y <= H_X + 1e-9}")

print("\n7. TABLA EXPLICATIVA DE ALERTAS (regla esperada: alto -> extendido, resto -> estandar)")
print("-" * 64)
regla = {"bajo": "estandar", "medio": "estandar", "alto": "extendido"}
ok = mal = 0
print(f"{'Estado X':<10}{'Decision Y':<12}{'Registros':>10}  Resultado")
for x in ESTADOS_X:
    for y in DECISIONES_Y:
        c = n_xy[(x, y)]
        esperada = y == regla[x]
        ok, mal = ok + (c if esperada else 0), mal + (0 if esperada else c)
        print(f"{x:<10}{y:<12}{c:>10}  {'esperada' if esperada else 'NO esperada'}")
print(f"   Esperadas: {ok} | No esperadas: {mal}")
print("   Nota: Y se genero con la regla anterior (datos sinteticos), por eso H(Y|X)=0.")

print("\n8. RESUMEN")
print(f"   H(X)={H_X:.4f}  H(Y)={H_Y:.4f}  H(X,Y)={H_XY:.4f}  H(X|Y)={H_X_dado_Y:.4f}  "
      f"H(Y|X)={H_Y_dado_X:.4f}  I(X;Y)={I1:.4f}  (bits)")
