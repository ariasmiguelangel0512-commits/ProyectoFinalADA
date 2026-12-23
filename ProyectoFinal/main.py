"""Menú principal interactivo para el laboratorio Banco UV (ADA - Univalle)."""

from __future__ import annotations

import math
import os
import sqlite3
from datetime import date

from busquedas import (
    busqueda_binaria_arreglo,
    busqueda_lineal_lista,
    ejecutar_experimento_comparativo,
)
from db.crear_bd import RUTA_DB_DEFECTO, conectar, inicializar_bd
from lista_doble import ListaDoblementeEnlazada
from merge_sort import (
    clave_documento,
    clave_nombre_completo,
    clave_saldo_total,
    exportar_clientes_csv,
    merge_sort,
    merge_sort_con_pasos,
)

RUTA_BASE = os.path.dirname(os.path.abspath(__file__))
RUTA_CSV_DEFECTO = os.path.join(RUTA_BASE, "salida", "clientes_ordenados.csv")


def formatear_cop(valor: float) -> str:
    return f"${valor:,.2f} COP"


def mostrar_cliente_detallado(cliente: dict) -> None:
    print("-" * 62)
    print(f"Documento      : {cliente['documento']}")
    print(f"Nombre completo: {cliente['apellidos']}, {cliente['nombres']}")
    print(f"Correo         : {cliente['correo']}")
    print(f"Teléfono       : {cliente['telefono']}")
    print(f"Registro       : {cliente['fecha_registro']}")
    cuentas = cliente.get("cuentas", [])
    if not cuentas:
        print("Cuentas        : (Sin cuentas registradas)")
    else:
        print("Cuentas        :")
        for c in cuentas:
            print(
                f"  - {c['numero_cuenta']} | {c['tipo']:<9} | Saldo: {formatear_cop(c['saldo'])}"
            )
    print(f"Saldo total    : {formatear_cop(cliente.get('saldo_total', 0.0))}")
    print("-" * 62)


def confirmar_accion(mensaje: str) -> bool:
    while True:
        respuesta = input(f"{mensaje} (s/n): ").strip().lower()
        if respuesta in ("s", "si", "sí"):
            return True
        if respuesta in ("n", "no"):
            return False
        print("Por favor responda únicamente 's' o 'n'.")


def recargar_lista(conexion: sqlite3.Connection, lista: ListaDoblementeEnlazada) -> None:
    total = lista.cargar_desde_bd(conexion)
    print(f"Lista doblemente enlazada sincronizada ({total} clientes en memoria).")


def agregar_cliente_interactivo(
    conexion: sqlite3.Connection, lista: ListaDoblementeEnlazada
) -> None:
    print("\n--- Alta de nuevo cliente ---")
    documento = input("Documento: ").strip()
    if not documento:
        print("El documento no puede estar vacío.")
        return

    nombres = input("Nombres: ").strip()
    apellidos = input("Apellidos: ").strip()
    correo = input("Correo: ").strip()
    telefono = input("Teléfono: ").strip()
    numero_cuenta = input("Número de cuenta inicial: ").strip()
    tipo = input("Tipo de cuenta (AHORROS / CORRIENTE): ").strip().upper()
    if tipo not in ("AHORROS", "CORRIENTE"):
        print("Tipo inválido. Debe ser AHORROS o CORRIENTE.")
        return

    try:
        saldo = float(input("Saldo inicial (COP): ").strip())
        if saldo < 0:
            print("El saldo no puede ser negativo.")
            return
    except ValueError:
        print("Saldo inválido.")
        return

    fecha_registro = date.today().isoformat()
    try:
        cursor = conexion.execute(
            """
            INSERT INTO clientes (documento, nombres, apellidos, correo, telefono, fecha_registro)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (documento, nombres, apellidos, correo, telefono, fecha_registro),
        )
        cliente_id = cursor.lastrowid
        conexion.execute(
            """
            INSERT INTO cuentas (numero_cuenta, cliente_id, tipo, saldo)
            VALUES (?, ?, ?, ?)
            """,
            (numero_cuenta, cliente_id, tipo, saldo),
        )
        conexion.commit()
    except sqlite3.IntegrityError as exc:
        conexion.rollback()
        print(f"Error de integridad en SQLite: {exc}")
        return

    nuevo_cliente = {
        "id": cliente_id,
        "documento": documento,
        "nombres": nombres,
        "apellidos": apellidos,
        "correo": correo,
        "telefono": telefono,
        "fecha_registro": fecha_registro,
        "cuentas": [{"numero_cuenta": numero_cuenta, "tipo": tipo, "saldo": saldo}],
        "saldo_total": saldo,
    }
    lista.insertar_al_final(nuevo_cliente)
    print(f"Cliente {nombres} {apellidos} agregado a SQLite y a la lista doble.")


def agregar_cuenta_interactiva(
    conexion: sqlite3.Connection, lista: ListaDoblementeEnlazada
) -> None:
    print("\n--- Alta de cuenta adicional ---")
    documento = input("Documento del cliente existente: ").strip()
    cliente, _ = busqueda_lineal_lista(lista, documento)
    if cliente is None:
        print(f"No se encontró cliente con documento {documento}.")
        return

    numero_cuenta = input("Número de la nueva cuenta: ").strip()
    tipo = input("Tipo de cuenta (AHORROS / CORRIENTE): ").strip().upper()
    if tipo not in ("AHORROS", "CORRIENTE"):
        print("Tipo inválido. Debe ser AHORROS o CORRIENTE.")
        return

    try:
        saldo = float(input("Saldo inicial (COP): ").strip())
        if saldo < 0:
            print("El saldo no puede ser negativo.")
            return
    except ValueError:
        print("Saldo inválido.")
        return

    try:
        conexion.execute(
            """
            INSERT INTO cuentas (numero_cuenta, cliente_id, tipo, saldo)
            VALUES (?, ?, ?, ?)
            """,
            (numero_cuenta, cliente["id"], tipo, saldo),
        )
        conexion.commit()
    except sqlite3.IntegrityError as exc:
        conexion.rollback()
        print(f"Error de integridad en SQLite: {exc}")
        return

    recargar_lista(conexion, lista)
    print("Cuenta agregada correctamente.")


def eliminar_cliente_interactivo(
    conexion: sqlite3.Connection, lista: ListaDoblementeEnlazada
) -> None:
    print("\n--- Baja de cliente ---")
    documento = input("Documento del cliente a eliminar: ").strip()
    cliente, pasos = busqueda_lineal_lista(lista, documento)
    if cliente is None:
        print(f"No se encontró cliente con documento {documento} (pasos: {pasos}).")
        return

    mostrar_cliente_detallado(cliente)
    if not confirmar_accion(
        f"¿Confirma eliminar definitivamente al cliente {cliente['nombres']} {cliente['apellidos']} y sus cuentas?"
    ):
        _, msg = lista.eliminar_por_documento(documento, confirmado=False)
        print(msg)
        return

    conexion.execute("DELETE FROM clientes WHERE documento = ?", (documento,))
    conexion.commit()
    _, msg = lista.eliminar_por_documento(documento, confirmado=True)
    print(f"{msg} Registro eliminado también en SQLite.")


def mostrar_recorrido(clientes: list[dict], pasos: int, titulo: str) -> None:
    print(f"\n--- {titulo} (pasos: {pasos}) ---")
    limite = 15
    for i, c in enumerate(clientes[:limite], start=1):
        print(
            f"{i:2d}. {c['documento']} | {c['apellidos']}, {c['nombres']} | "
            f"Cuentas: {len(c['cuentas'])} | Saldo: {formatear_cop(c['saldo_total'])}"
        )
    if len(clientes) > limite:
        print(f"... ({len(clientes) - limite} clientes adicionales omitidos en vista previa)")


def mostrar_menu() -> None:
    print("\n" + "=" * 62)
    print("   BANCO UV — Análisis y Diseño de Algoritmos (ADA)")
    print("=" * 62)
    print(" 1. Regenerar BD SQLite (60 clientes iniciales)")
    print(" 2. Recorrer lista doble ADELANTE (cabeza -> cola)")
    print(" 3. Recorrer lista doble ATRÁS (cola -> cabeza)")
    print(" 4. Consultar cliente por documento")
    print(" 5. Agregar nuevo cliente y cuenta inicial")
    print(" 6. Agregar cuenta adicional a cliente existente")
    print(" 7. Eliminar cliente (con confirmación s/n)")
    print(" 8. Búsqueda LINEAL en lista doble (reporta pasos)")
    print(" 9. Búsqueda BINARIA en arreglo ordenado (reporta pasos)")
    print("10. Comparación empírica (pasos vs n y log2(n))")
    print("11. Ordenar con Merge Sort propio y exportar CSV")
    print(" 0. Salir")
    print("=" * 62)


def main() -> None:
    inicializar_bd(RUTA_DB_DEFECTO, cantidad_clientes=60, reiniciar=False)
    conexion = conectar(RUTA_DB_DEFECTO)
    lista = ListaDoblementeEnlazada()
    recargar_lista(conexion, lista)

    try:
        while True:
            mostrar_menu()
            opcion = input("Seleccione una opción: ").strip()

            if opcion == "1":
                if confirmar_accion("Esto reemplazará los datos actuales por 60 clientes iniciales. ¿Continuar?"):
                    conexion.close()
                    c_cli, c_cta = inicializar_bd(RUTA_DB_DEFECTO, cantidad_clientes=60, reiniciar=True)
                    conexion = conectar(RUTA_DB_DEFECTO)
                    recargar_lista(conexion, lista)
                    print(f"Base regenerada: {c_cli} clientes y {c_cta} cuentas.")

            elif opcion == "2":
                clientes, pasos = lista.recorrer_adelante()
                mostrar_recorrido(clientes, pasos, "Recorrido ADELANTE (cabeza -> cola)")

            elif opcion == "3":
                clientes, pasos = lista.recorrer_atras()
                mostrar_recorrido(clientes, pasos, "Recorrido ATRÁS (cola -> cabeza)")

            elif opcion == "4":
                doc = input("Documento a consultar: ").strip()
                cliente, pasos = busqueda_lineal_lista(lista, doc)
                if cliente is None:
                    print(f"Cliente no encontrado. Pasos realizados: {pasos}")
                else:
                    print(f"Cliente encontrado en {pasos} paso(s):")
                    mostrar_cliente_detallado(cliente)

            elif opcion == "5":
                agregar_cliente_interactivo(conexion, lista)

            elif opcion == "6":
                agregar_cuenta_interactiva(conexion, lista)

            elif opcion == "7":
                eliminar_cliente_interactivo(conexion, lista)

            elif opcion == "8":
                doc = input("Documento para búsqueda LINEAL: ").strip()
                cliente, pasos = busqueda_lineal_lista(lista, doc)
                n = len(lista)
                if cliente is None:
                    print(f"NO encontrado. Pasos medidos: {pasos} (n = {n}).")
                else:
                    print(f"Encontrado en {pasos} paso(s) de n = {n}:")
                    mostrar_cliente_detallado(cliente)

            elif opcion == "9":
                doc = input("Documento para búsqueda BINARIA: ").strip()
                arreglo = merge_sort(lista.a_arreglo(), clave_documento)
                n = len(arreglo)
                cliente, pasos = busqueda_binaria_arreglo(arreglo, doc)
                cota = math.ceil(math.log2(n + 1)) if n > 0 else 0
                if cliente is None:
                    print(f"NO encontrado. Pasos medidos: {pasos} (cota teórica ≈ {cota}).")
                else:
                    print(f"Encontrado en {pasos} paso(s) (n = {n}, cota log2(n+1) ≈ {cota}):")
                    mostrar_cliente_detallado(cliente)

            elif opcion == "10":
                resultados = ejecutar_experimento_comparativo()
                print("\n--- Comparación empírica: Búsqueda Lineal vs Binaria ---")
                print(
                    f"{'n':>6} | {'log2(n)':>8} | {'Lin.Prom':>8} | {'Lin.Peor':>8} | "
                    f"{'Bin.Prom':>8} | {'Bin.Peor':>8}"
                )
                print("-" * 62)
                for r in resultados:
                    print(
                        f"{r['n']:>6} | {r['log2_n']:>8.2f} | {r['lineal_prom']:>8.2f} | "
                        f"{r['lineal_peor']:>8d} | {r['binaria_prom']:>8.2f} | {r['binaria_peor']:>8d}"
                    )

            elif opcion == "11":
                print("Criterio de ordenamiento:")
                print("  1. Apellidos + Nombre (ascendente)")
                print("  2. Saldo total (descendente)")
                criterio = input("Seleccione criterio (1/2): ").strip()
                arreglo = lista.a_arreglo()
                if criterio == "2":
                    ordenados, comparaciones = merge_sort_con_pasos(
                        arreglo, clave_saldo_total, descendente=True
                    )
                    desc = "saldo total (descendente)"
                else:
                    ordenados, comparaciones = merge_sort_con_pasos(
                        arreglo, clave_nombre_completo, descendente=False
                    )
                    desc = "apellidos + nombre (ascendente)"

                ruta = exportar_clientes_csv(ordenados, RUTA_CSV_DEFECTO)
                n = len(ordenados)
                nlogn = round(n * math.log2(n), 2) if n > 1 else 0
                print(f"\nMerge Sort completado por {desc}.")
                print(f"n = {n} | Comparaciones medidas: {comparaciones} | n·log2(n) ≈ {nlogn}")
                print(f"CSV exportado en: {ruta}")

            elif opcion == "0":
                print("Cerrando Banco UV. ¡Hasta pronto!")
                break
            else:
                print("Opción no válida. Intente nuevamente.")
    finally:
        conexion.close()


if __name__ == "__main__":
    main()
