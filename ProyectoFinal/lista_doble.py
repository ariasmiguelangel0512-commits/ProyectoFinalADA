"""Implementación de una lista doblemente enlazada de clientes para Banco UV."""

from __future__ import annotations

import sqlite3
from typing import Any


class NodoCliente:
    """Nodo de la lista doblemente enlazada."""

    def __init__(self, cliente: dict[str, Any]) -> None:
        self.cliente: dict[str, Any] = cliente
        self.anterior: NodoCliente | None = None
        self.siguiente: NodoCliente | None = None


class ListaDoblementeEnlazada:
    """Lista doblemente enlazada con soporte de recorrido en ambos sentidos."""

    def __init__(self) -> None:
        self.cabeza: NodoCliente | None = None
        self.cola: NodoCliente | None = None
        self.tamano: int = 0

    def esta_vacia(self) -> bool:
        return self.cabeza is None

    def __len__(self) -> int:
        return self.tamano

    def limpiar(self) -> None:
        self.cabeza = None
        self.cola = None
        self.tamano = 0

    def insertar_al_final(self, cliente: dict[str, Any]) -> NodoCliente:
        """Inserta un nuevo nodo al final (cola) en tiempo O(1)."""
        nuevo = NodoCliente(cliente)
        if self.esta_vacia():
            self.cabeza = nuevo
            self.cola = nuevo
        else:
            assert self.cola is not None
            nuevo.anterior = self.cola
            self.cola.siguiente = nuevo
            self.cola = nuevo
        self.tamano += 1
        return nuevo

    def insertar_al_inicio(self, cliente: dict[str, Any]) -> NodoCliente:
        """Inserta un nuevo nodo al inicio (cabeza) en tiempo O(1)."""
        nuevo = NodoCliente(cliente)
        if self.esta_vacia():
            self.cabeza = nuevo
            self.cola = nuevo
        else:
            assert self.cabeza is not None
            nuevo.siguiente = self.cabeza
            self.cabeza.anterior = nuevo
            self.cabeza = nuevo
        self.tamano += 1
        return nuevo

    def cargar_desde_bd(self, conexion: sqlite3.Connection) -> int:
        """Carga todos los clientes y sus cuentas desde SQLite a la lista doble."""
        self.limpiar()
        filas_clientes = conexion.execute(
            """
            SELECT id, documento, nombres, apellidos, correo, telefono, fecha_registro
            FROM clientes
            ORDER BY id ASC
            """
        ).fetchall()

        filas_cuentas = conexion.execute(
            """
            SELECT id, numero_cuenta, cliente_id, tipo, saldo
            FROM cuentas
            ORDER BY id ASC
            """
        ).fetchall()

        cuentas_por_cliente: dict[int, list[dict[str, Any]]] = {}
        for fc in filas_cuentas:
            c_id = fc["cliente_id"]
            cuentas_por_cliente.setdefault(c_id, []).append(
                {
                    "id": fc["id"],
                    "numero_cuenta": fc["numero_cuenta"],
                    "tipo": fc["tipo"],
                    "saldo": float(fc["saldo"]),
                }
            )

        for row in filas_clientes:
            cuentas = cuentas_por_cliente.get(row["id"], [])
            saldo_total = round(sum(c["saldo"] for c in cuentas), 2)
            cliente = {
                "id": row["id"],
                "documento": row["documento"],
                "nombres": row["nombres"],
                "apellidos": row["apellidos"],
                "correo": row["correo"],
                "telefono": row["telefono"],
                "fecha_registro": row["fecha_registro"],
                "cuentas": cuentas,
                "saldo_total": saldo_total,
            }
            self.insertar_al_final(cliente)

        return self.tamano

    def recorrer_adelante(self) -> tuple[list[dict[str, Any]], int]:
        """Recorre de cabeza a cola contando pasos (nodos visitados)."""
        resultado: list[dict[str, Any]] = []
        pasos = 0
        actual = self.cabeza
        while actual is not None:
            pasos += 1
            resultado.append(actual.cliente)
            actual = actual.siguiente
        return resultado, pasos

    def recorrer_atras(self) -> tuple[list[dict[str, Any]], int]:
        """Recorre de cola a cabeza contando pasos (nodos visitados)."""
        resultado: list[dict[str, Any]] = []
        pasos = 0
        actual = self.cola
        while actual is not None:
            pasos += 1
            resultado.append(actual.cliente)
            actual = actual.anterior
        return resultado, pasos

    def buscar_por_documento(self, documento: str) -> tuple[NodoCliente | None, int]:
        """Búsqueda lineal de un nodo por documento contando comparaciones."""
        doc_objetivo = documento.strip()
        pasos = 0
        actual = self.cabeza
        while actual is not None:
            pasos += 1
            if actual.cliente["documento"] == doc_objetivo:
                return actual, pasos
            actual = actual.siguiente
        return None, pasos

    def eliminar_por_documento(
        self, documento: str, confirmado: bool = False
    ) -> tuple[dict[str, Any] | None, str]:
        """Elimina un nodo solo si el usuario confirmó explícitamente."""
        if not confirmado:
            return None, "Eliminación cancelada por el usuario."

        nodo, _ = self.buscar_por_documento(documento)
        if nodo is None:
            return None, f"No se encontró cliente con documento {documento}."

        if nodo.anterior is not None:
            nodo.anterior.siguiente = nodo.siguiente
        else:
            self.cabeza = nodo.siguiente

        if nodo.siguiente is not None:
            nodo.siguiente.anterior = nodo.anterior
        else:
            self.cola = nodo.anterior

        nodo.anterior = None
        nodo.siguiente = None
        self.tamano -= 1
        return nodo.cliente, "Cliente eliminado de la lista doblemente enlazada."

    def a_arreglo(self) -> list[dict[str, Any]]:
        """Convierte la lista doble en una lista de Python (arreglo) para DyV."""
        clientes, _ = self.recorrer_adelante()
        return clientes
