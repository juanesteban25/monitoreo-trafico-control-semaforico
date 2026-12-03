import pandas as pd

df = pd.read_csv("datos_trafico.csv")

print("TOTAL DE REGISTROS:", len(df))
print("VALORES FALTANTES:", df.isnull().sum().sum())
print("REGISTROS DUPLICADOS:", df.duplicated().sum())

print("\nDUPLICADOS EN registro_id:")
print(df["registro_id"].duplicated().sum())

print("\nVALORES DE estado_X:")
print(df["estado_X"].value_counts())

print("\nVALORES DE decision_Y:")
print(df["decision_Y"].value_counts())

print("\nRANGO DE vehiculos_cola:")
print(df["vehiculos_cola"].min(),
      df["vehiculos_cola"].max())