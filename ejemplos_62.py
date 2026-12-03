# Seccion 6.2/6.3: tres eventos de estados diferentes (registros 247, 169 y 80)
from codificacion_16bits import ARCHIVO_CSV, buscar_registro, cargar_registros, fila_a_trama

registros = cargar_registros(ARCHIVO_CSV)
for id_reg in ("247", "169", "80"):
    fila = buscar_registro(registros, id_reg)
    t = fila_a_trama(fila)  # misma funcion que usa el simulador
    print(f"\nRegistro: {id_reg}")
    print("Estado:", fila["estado_X"], "| vehiculos_cola:", fila["vehiculos_cola"], "| secuencia:", fila["secuencia"])
    print("X:", t[0:2])
    print("Emisor:", t[2:6])
    print("Valor:", t[6:12])
    print("Secuencia:", t[12:16])
    print("Trama:", t)
    print("Longitud:", len(t), "bits")
