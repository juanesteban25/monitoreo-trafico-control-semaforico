# CODIFICACION BINARIA: usa la MISMA trama que el simulador (codificacion_16bits.py)
from codificacion_16bits import ARCHIVO_CSV, cargar_registros, desempaquetar_16bits, fila_a_trama


def main() -> None:
    registros = cargar_registros(ARCHIVO_CSV)
    print("=" * 60 + "\nCODIFICACION BINARIA\n" + "=" * 60)
    print("Registros encontrados:", len(registros))
    print("Estructura: X(2) | emisor(4) | valor(6) | secuencia(4)")

    print("\nPRIMEROS 10 MENSAJES\n" + "-" * 60)
    for idx, fila in enumerate(registros[:10]):
        t = fila_a_trama(fila, idx)
        print(f"Registro: {fila['registro_id']} | Estado: {fila['estado_X']} "
              f"| Cola: {fila['vehiculos_cola']} | Seq: {fila['secuencia']}")
        print(f"Campos: {t[0:2]} | {t[2:6]} | {t[6:12]} | {t[12:16]}")
        print(f"Trama: {t}  ({len(t)} bits)\n" + "-" * 60)

    tramas = [fila_a_trama(f, i) for i, f in enumerate(registros)]
    todas_16 = all(len(t) == 16 for t in tramas)
    ida_vuelta = True
    for fila, t in zip(registros, tramas):
        c = desempaquetar_16bits(t)
        if (c["codigo_x"] != str(fila["codigo_X"]).zfill(2)
                or c["id_interseccion"] != int(fila["interseccion_id"])
                or c["vehiculos"] != int(fila["vehiculos_cola"])
                or c["secuencia"] != int(fila["secuencia"]) % 16):
            ida_vuelta = False
            break

    print("\nRESULTADOS\n" + "-" * 60)
    print("Total de tramas:", len(tramas))
    print("Todas tienen 16 bits:", todas_16)
    print("Ida y vuelta (X, emisor, valor, secuencia) correcta:", ida_vuelta)
    print("=" * 60)


if __name__ == "__main__":
    main()
