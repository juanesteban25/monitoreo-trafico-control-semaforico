
import csv
import random

# 1. Configuración de la simulación
random.seed(42)

TOTAL_REGISTROS = 300
ID_INTERSECCION = 1

registros = []

# 2. Generación de observaciones
# Creamos 100 registros para cada nivel de tráfico
for estado in ["bajo", "medio", "alto"]:

    for i in range(100):

        # Generar cantidad de vehículos según el estado
        if estado == "bajo":
            vehiculos = random.randint(0, 8)
            codigo_x = "00"

        elif estado == "medio":
            vehiculos = random.randint(9, 18)
            codigo_x = "01"

        else:
            vehiculos = random.randint(19, 30)
            codigo_x = "10"

        # 3. Decisión del semáforo (variable Y)
        if estado == "alto":
            decision = "extendido"
            codigo_y = "1"
        else:
            decision = "estandar"
            codigo_y = "0"

        registros.append({
            "registro_id": len(registros) + 1,
            "interseccion_id": ID_INTERSECCION,
            "periodo_segundos": 60,
            "vehiculos_cola": vehiculos,
            "estado_X": estado,
            "codigo_X": codigo_x,
            "decision_Y": decision,
            "codigo_Y": codigo_y,
            "secuencia": len(registros) % 16
        })

# 4. Mezclar los registros para simular observaciones
random.shuffle(registros)

# 5. Guardar los datos en un archivo CSV
nombre_archivo = "datos_trafico.csv"

with open(nombre_archivo, "w", newline="", encoding="utf-8") as archivo:
    campos = registros[0].keys()

    escritor = csv.DictWriter(
        archivo,
        fieldnames=campos
    )

    escritor.writeheader()
    escritor.writerows(registros)

# 6. Mostrar resultados
print("SIMULACIÓN GENERADA CORRECTAMENTE")
print("---------------------------------")
print("Total de registros:", len(registros))
print("Archivo creado:", nombre_archivo)

# 7. Contar los estados de X
conteo_x = {
    "bajo": 0,
    "medio": 0,
    "alto": 0
}

conteo_y = {
    "estandar": 0,
    "extendido": 0
}

for registro in registros:
    conteo_x[registro["estado_X"]] += 1
    conteo_y[registro["decision_Y"]] += 1

print("\nFrecuencias de X:")
for estado, cantidad in conteo_x.items():
    print(estado, ":", cantidad)

print("\nFrecuencias de Y:")
for decision, cantidad in conteo_y.items():
    print(decision, ":", cantidad)
