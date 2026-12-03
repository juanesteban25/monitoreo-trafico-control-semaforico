import pandas as pd

df = pd.read_csv("datos_trafico.csv")
for col in ("estado_X", "decision_Y"):
    df[col] = df[col].astype(str).str.strip().str.lower()

# Tabla de frecuencias conjuntas (filas = decision Y, columnas = estado X)
tabla = pd.crosstab(df["decision_Y"], df["estado_X"]).reindex(
    index=["estandar", "extendido"], columns=["bajo", "medio", "alto"], fill_value=0)
porcentajes = tabla.div(tabla.sum(axis=1), axis=0) * 100

print("\nTABLA DE FRECUENCIAS")
print(tabla)
print("\nPORCENTAJES CONDICIONALES (%)  [dentro de cada decision]")
print(porcentajes.round(2))

print("\nESTADO(S) MAS REPRESENTADO(S) POR DECISION")
for decision in porcentajes.index:
    maximo = porcentajes.loc[decision].max()
    ganadores = [e for e in porcentajes.columns if abs(porcentajes.loc[decision, e] - maximo) < 1e-9]
    if len(ganadores) > 1:
        print(f"{decision}: empate entre {' y '.join(ganadores)} ({maximo:.2f} % cada uno)")
    else:
        print(f"{decision}: {ganadores[0]} ({maximo:.2f} %)")
