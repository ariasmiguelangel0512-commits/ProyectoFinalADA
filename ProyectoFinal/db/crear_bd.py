"""Creación y población inicial de la base de datos SQLite para Banco UV."""

from __future__ import annotations

import os
import random
import sqlite3
from datetime import date, timedelta

RUTA_BASE = os.path.dirname(os.path.abspath(__file__))
RUTA_SCHEMA = os.path.join(RUTA_BASE, "schema.sql")
RUTA_DB_DEFECTO = os.path.join(RUTA_BASE, "banco.db")

NOMBRES = [
    "Andrés", "Camila", "Daniel", "Daniela", "David", "Esteban", "Felipe",
    "Gabriela", "Isabela", "Javier", "Juliana", "Laura", "Lucas", "Manuela",
    "Mariana", "Mateo", "Miguel", "Natalia", "Nicolás", "Paula", "Samuel",
    "Santiago", "Sara", "Sebastián", "Sofía", "Tomás", "Valentina", "Valeria",
]

APELLIDOS = [
    "Arias", "Bedoya", "Betancourt", "Cardona", "Castaño", "Castro", "Escobar",
    "Giraldo", "Gómez", "Gutiérrez", "Hernández", "Jiménez", "López", "Martínez",
    "Mejía", "Montoya", "Morales", "Muñoz", "Ospina", "Patiño", "Ramírez",
    "Restrepo", "Ríos", "Rodríguez", "Rojas", "Salazar", "Sánchez", "Vargas",
    "Vélez", "Zapata",
]


def conectar(ruta_db: str = RUTA_DB_DEFECTO) -> sqlite3.Connection:
    """Abre una conexión SQLite con llaves foráneas habilitadas."""
    os.makedirs(os.path.dirname(os.path.abspath(ruta_db)), exist_ok=True)
    conexion = sqlite3.connect(ruta_db)
    conexion.row_factory = sqlite3.Row
    conexion.execute("PRAGMA foreign_keys = ON;")
    return conexion


def crear_esquema(conexion: sqlite3.Connection) -> None:
    """Ejecuta el archivo schema.sql para crear las tablas si no existen."""
    with open(RUTA_SCHEMA, "r", encoding="utf-8") as archivo:
        conexion.executescript(archivo.read())
    conexion.commit()


def generar_datos_iniciales(
    conexion: sqlite3.Connection,
    cantidad_clientes: int = 60,
    semilla: int = 2724,
) -> tuple[int, int]:
    """Inserta clientes y cuentas iniciales de forma reproducible."""
    if cantidad_clientes < 50:
        raise ValueError("El proyecto exige un mínimo de 50 clientes iniciales.")

    rng = random.Random(semilla)
    documentos_usados: set[str] = set()
    cuentas_usadas: set[str] = set()
    fecha_base = date(2024, 1, 15)

    clientes_creados = 0
    cuentas_creadas = 0

    for i in range(1, cantidad_clientes + 1):
        while True:
            doc = str(rng.randint(1000000000, 1199999999))
            if doc not in documentos_usados:
                documentos_usados.add(doc)
                break

        nombre = f"{rng.choice(NOMBRES)} {rng.choice(NOMBRES)}"
        apellido = f"{rng.choice(APELLIDOS)} {rng.choice(APELLIDOS)}"
        usuario_correo = (
            f"{nombre.split()[0].lower()}.{apellido.split()[0].lower()}{i}"
            "@correounivalle.edu.co"
        )
        # Normalización simple de tildes para correos válidos
        for orig, dest in (("á", "a"), ("é", "e"), ("í", "i"), ("ó", "o"), ("ú", "u"), ("ñ", "n")):
            usuario_correo = usuario_correo.replace(orig, dest)

        telefono = f"3{rng.randint(10, 22)}{rng.randint(1000000, 9999999)}"
        fecha_reg = (fecha_base + timedelta(days=rng.randint(0, 700))).isoformat()

        cursor = conexion.execute(
            """
            INSERT INTO clientes (documento, nombres, apellidos, correo, telefono, fecha_registro)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (doc, nombre, apellido, usuario_correo, telefono, fecha_reg),
        )
        cliente_id = cursor.lastrowid
        clientes_creados += 1

        # Cada cliente tiene 1 o 2 cuentas (AHORROS / CORRIENTE)
        cantidad_cuentas = 2 if rng.random() < 0.45 else 1
        tipos_disponibles = ["AHORROS", "CORRIENTE"]
        rng.shuffle(tipos_disponibles)

        for idx in range(cantidad_cuentas):
            tipo = tipos_disponibles[idx]
            prefijo = "10" if tipo == "AHORROS" else "20"
            while True:
                num_cta = f"{prefijo}{rng.randint(10000000, 99999999)}"
                if num_cta not in cuentas_usadas:
                    cuentas_usadas.add(num_cta)
                    break

            if tipo == "AHORROS":
                saldo = round(rng.uniform(150_000, 18_500_000), 2)
            else:
                saldo = round(rng.uniform(500_000, 32_000_000), 2)

            conexion.execute(
                """
                INSERT INTO cuentas (numero_cuenta, cliente_id, tipo, saldo)
                VALUES (?, ?, ?, ?)
                """,
                (num_cta, cliente_id, tipo, saldo),
            )
            cuentas_creadas += 1

    conexion.commit()
    return clientes_creados, cuentas_creadas


def inicializar_bd(
    ruta_db: str = RUTA_DB_DEFECTO,
    cantidad_clientes: int = 60,
    reiniciar: bool = False,
) -> tuple[int, int]:
    """Crea la base de datos y la puebla si está vacía o si reiniciar=True."""
    if reiniciar and os.path.exists(ruta_db):
        os.remove(ruta_db)

    conexion = conectar(ruta_db)
    try:
        crear_esquema(conexion)
        total_actual = conexion.execute("SELECT COUNT(*) FROM clientes").fetchone()[0]
        if total_actual == 0:
            return generar_datos_iniciales(conexion, cantidad_clientes=cantidad_clientes)
        total_cuentas = conexion.execute("SELECT COUNT(*) FROM cuentas").fetchone()[0]
        return total_actual, total_cuentas
    finally:
        conexion.close()


if __name__ == "__main__":
    c_cli, c_cta = inicializar_bd(reiniciar=True)
    print(f"Base de datos creada exitosamente en: {RUTA_DB_DEFECTO}")
    print(f"Clientes registrados: {c_cli} | Cuentas registradas: {c_cta}")
