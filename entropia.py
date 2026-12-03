# FASE 4: entropia discreta, limites, extremos y grafica de contribuciones
import math
from collections import Counter

import matplotlib
matplotlib.use("Agg")                       # no abre ventanas: apto para ejecucion automatica
import matplotlib.pyplot as plt

from entropia_lib import DECISIONES_Y, ESTADOS_X, cargar_xy, entropia

pares = cargar_xy()
total = len(pares)
prob_x = {x: c / total for x, c in ((x, Counter(x for x, _ in pares)[x]) for x in ESTADOS_X)}
prob_y = {y: c / total for y, c in ((y, Counter(y for _, y in pares)[y]) for y in DECISIONES_Y)}

hx, hy = entropia(prob_x.values()), entropia(prob_y.values())
max_x, max_y = math.log2(len(ESTADOS_X)), math.log2(len(DECISIONES_Y))

print("\n========== ENTROPIA DISCRETA ==========")
print("Sumandos de H(X):", " + ".join(f"{-p * math.log2(p):.4f}" for p in prob_x.values()), "=", round(hx, 6))
print("Sumandos de H(Y):", " + ".join(f"{-p * math.log2(p):.4f}" for p in prob_y.values()), "=", round(hy, 6))
print(f"H(X) = {hx:.6f} bits  (0 <= H <= log2|X| = {max_x:.6f})")
print(f"H(Y) = {hy:.6f} bits  (0 <= H <= log2|Y| = {max_y:.6f})")
print(f"Razon H(X)/log2|X| = {hx / max_x * 100:.2f} %   |   H(Y)/log2|Y| = {hy / max_y * 100:.2f} %")

print("\nPRUEBAS DE EXTREMOS (distribuciones externas a la muestra)")
print("  Un unico estado con p = 1  [1, 0, 0]          ->", round(entropia([1, 0, 0]), 6), "bits (minimo)")
print("  Uniforme sobre 3 estados   [1/3, 1/3, 1/3]    ->", round(entropia([1 / 3] * 3), 6), "bits (= log2 3)")
print("  Uniforme sobre 2 estados   [1/2, 1/2]         ->", round(entropia([0.5, 0.5]), 6), "bits (= log2 2)")
print("  Sesgada                    [0.8, 0.15, 0.05]  ->", round(entropia([0.8, 0.15, 0.05]), 6), "bits (< log2 3)")

contribuciones = [-p * math.log2(p) if p > 0 else 0 for p in prob_x.values()]
fig, ax = plt.subplots(figsize=(9, 5))
pos, ancho = range(len(ESTADOS_X)), 0.35
ax.bar([p - ancho / 2 for p in pos], list(prob_x.values()), ancho, label="Probabilidad P(x)")
ax.bar([p + ancho / 2 for p in pos], contribuciones, ancho, label="Contribucion a H(X) (bits)")
ax.set_xticks(list(pos)); ax.set_xticklabels(ESTADOS_X)
ax.set_title(f"Probabilidades y contribuciones a la entropia del trafico\n"
             f"Fuente: datos_trafico.csv (sinteticos, N = {total}) | H(X) = {hx:.4f} bits", fontsize=10)
ax.set_xlabel("Estado del trafico"); ax.set_ylabel("Valor (probabilidad / bits)")
ax.set_ylim(0, max(contribuciones) * 1.35)            # deja aire para que la leyenda no tape barras
ax.legend(loc="upper center", ncol=2); ax.grid(axis="y", alpha=0.3)
fig.tight_layout(); fig.savefig("grafica_entropia.png", dpi=300); plt.close(fig)
print("\nGrafica guardada como grafica_entropia.png")
