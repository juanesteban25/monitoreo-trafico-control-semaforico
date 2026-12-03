
import csv
import math

# 1. Leer los datos generados
registros = []

with open("datos_trafico.csv", "r", encoding="utf-8") as archivo:
    lector = csv.DictReader(archivo)

    for fila in lector:
        registros.append(fila)

total = len(registros)

# 2. Definir las categorías
estados_x = ["bajo", "medio", "alto"]
decisiones_y = ["estandar", "extendido"]

# 3. Inicializar los contadores
conteo_x = {x: 0 for x in estados_x}
conteo_y = {y: 0 for y in decisiones_y}

conteo_conjunto = {
    x: {y: 0 for y in decisiones_y}
    for x in estados_x
}

# 4. Contar las frecuencias
for registro in registros:
    x = registro["estado_X"]
    y = registro["decision_Y"]

    conteo_x[x] += 1
    conteo_y[y] += 1
    conteo_conjunto[x][y] += 1

# 5. Calcular probabilidades marginales
probabilidad_x = {
    x: conteo_x[x] / total
    for x in estados_x
}

probabilidad_y = {
    y: conteo_y[y] / total
    for y in decisiones_y
}

# 6. Calcular probabilidades conjuntas
probabilidad_conjunta = {
    x: {
        y: conteo_conjunto[x][y] / total
        for y in decisiones_y
    }
    for x in estados_x
}

# 7. Calcular entropía evitando log2(0)
def calcular_entropia(distribucion):
    entropia = 0

    for probabilidad in distribucion.values():
        if probabilidad > 0:
            entropia -= probabilidad * math.log2(probabilidad)

    return entropia

# 8. Calcular H(X) y H(Y)
hx = calcular_entropia(probabilidad_x)
hy = calcular_entropia(probabilidad_y)

# 9. Calcular H(X | Y)
# Incertidumbre del tráfico después de conocer
# la decisión del semáforo.

h_x_condicional_y = 0

for y in decisiones_y:

    py = probabilidad_y[y]

    if py > 0:
        distribucion_condicional = {}

        for x in estados_x:
            pxy = probabilidad_conjunta[x][y]
            distribucion_condicional[x] = pxy / py

        h_x_dado_y = calcular_entropia(
            distribucion_condicional
        )

        h_x_condicional_y += py * h_x_dado_y

# 10. Calcular información mutua
informacion_mutua = hx - h_x_condicional_y

# 11. Mostrar resultados
print("\n========== ANALISIS DEL TRAFICO ==========")

print("\nFRECUENCIAS DE X")
for x in estados_x:
    print(x, ":", conteo_x[x])

print("\nFRECUENCIAS DE Y")
for y in decisiones_y:
    print(y, ":", conteo_y[y])

print("\nTABLA DE FRECUENCIAS CONJUNTAS")

print("Estado X | Estandar | Extendido | Total")

for x in estados_x:
    total_fila = sum(conteo_conjunto[x].values())

    print(
        x,
        "|", conteo_conjunto[x]["estandar"],
        "|", conteo_conjunto[x]["extendido"],
        "|", total_fila
    )

print("\nPROBABILIDADES MARGINALES DE X")
for x in estados_x:
    print(x, ":", round(probabilidad_x[x], 4))

print("\nPROBABILIDADES MARGINALES DE Y")
for y in decisiones_y:
    print(y, ":", round(probabilidad_y[y], 4))

print("\nPROBABILIDADES CONJUNTAS")
for x in estados_x:
    for y in decisiones_y:
        print(
            f"P({x}, {y}) =",
            round(probabilidad_conjunta[x][y], 4)
        )

print("\n========== ENTROPIA E INFORMACION ==========")

print("H(X) =", round(hx, 6), "bits")
print("H(Y) =", round(hy, 6), "bits")
print("H(X | Y) =", round(h_x_condicional_y, 6), "bits")
print("I(X;Y) =", round(informacion_mutua, 6), "bits")

print("\nVerificacion:")
print("Suma P(X) =", round(sum(probabilidad_x.values()), 4))
print("Suma P(Y) =", round(sum(probabilidad_y.values()), 4))
print("\nPROBABILIDADES CONDICIONALES P(X | Y)")

for y in decisiones_y:
    if probabilidad_y[y] > 0:
        print("\nCuando Y =", y)

        for x in estados_x:
            p_condicional = (
                probabilidad_conjunta[x][y]
                / probabilidad_y[y]
            )

            print(x, ":", round(p_condicional, 4))