"""Implementación propia de Merge Sort (Divide y Vencerás) sin sorted() ni list.sort()."""

from __future__ import annotations

import csv
import os
from typing import Any, Callable


def _mezclar(
    izquierda: list[dict[str, Any]],
    derecha: list[dict[str, Any]],
    clave_fn: Callable[[dict[str, Any]], Any],
    descendente: bool = False,
) -> tuple[list[dict[str, Any]], int]:
    """Combina dos sublistas ordenadas y devuelve (lista_mezclada, comparaciones)."""
    resultado: list[dict[str, Any]] = []
    i = 0
    j = 0
    comparaciones = 0

    while i < len(izquierda) and j < len(derecha):
        comparaciones += 1
        val_izq = clave_fn(izquierda[i])
        val_der = clave_fn(derecha[j])
        if descendente:
            tomar_izq = val_izq >= val_der
        else:
            tomar_izq = val_izq <= val_der

        if tomar_izq:
            resultado.append(izquierda[i])
            i += 1
        else:
            resultado.append(derecha[j])
            j += 1

    while i < len(izquierda):
        resultado.append(izquierda[i])
        i += 1

    while j < len(derecha):
        resultado.append(derecha[j])
        j += 1

    return resultado, comparaciones


def merge_sort_con_pasos(
    elementos: list[dict[str, Any]],
    clave_fn: Callable[[dict[str, Any]], Any],
    descendente: bool = False,
) -> tuple[list[dict[str, Any]], int]:
    """Ordena una lista usando Merge Sort propio y cuenta comparaciones realizadas."""
    if len(elementos) <= 1:
        return list(elementos), 0

    medio = len(elementos) // 2
    izq_ordenada, comp_izq = merge_sort_con_pasos(elementos[:medio], clave_fn, descendente)
    der_ordenada, comp_der = merge_sort_con_pasos(elementos[medio:], clave_fn, descendente)
    mezclada, comp_mezcla = _mezclar(izq_ordenada, der_ordenada, clave_fn, descendente)
    return mezclada, comp_izq + comp_der + comp_mezcla


def merge_sort(
    elementos: list[dict[str, Any]],
    clave_fn: Callable[[dict[str, Any]], Any],
    descendente: bool = False,
) -> list[dict[str, Any]]:
    """Interfaz simplificada de Merge Sort propio."""
    ordenados, _ = merge_sort_con_pasos(elementos, clave_fn, descendente)
    return ordenados


def clave_nombre_completo(cliente: dict[str, Any]) -> tuple[str, str, str]:
    """Ordena por apellidos, luego nombres y finalmente documento."""
    return (
        cliente["apellidos"].lower(),
        cliente["nombres"].lower(),
        cliente["documento"],
    )


def clave_documento(cliente: dict[str, Any]) -> str:
    """Ordena lexicográfica/numéricamente por documento de identidad."""
    return cliente["documento"]


def clave_saldo_total(cliente: dict[str, Any]) -> float:
    """Ordena por el saldo acumulado de todas las cuentas del cliente."""
    return float(cliente.get("saldo_total", 0.0))


def exportar_clientes_csv(clientes: list[dict[str, Any]], ruta_csv: str) -> str:
    """Exporta la lista de clientes ordenada a un archivo CSV UTF-8."""
    os.makedirs(os.path.dirname(os.path.abspath(ruta_csv)), exist_ok=True)
    encabezados = [
        "documento",
        "apellidos",
        "nombres",
        "correo",
        "telefono",
        "fecha_registro",
        "cantidad_cuentas",
        "tipos_cuentas",
        "saldo_total",
    ]
    with open(ruta_csv, "w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=encabezados)
        escritor.writeheader()
        for cli in clientes:
            cuentas = cli.get("cuentas", [])
            tipos = " / ".join(c["tipo"] for c in cuentas) if cuentas else "SIN CUENTA"
            escritor.writerow(
                {
                    "documento": cli["documento"],
                    "apellidos": cli["apellidos"],
                    "nombres": cli["nombres"],
                    "correo": cli["correo"],
                    "telefono": cli["telefono"],
                    "fecha_registro": cli["fecha_registro"],
                    "cantidad_cuentas": len(cuentas),
                    "tipos_cuentas": tipos,
                    "saldo_total": f"{float(cli.get('saldo_total', 0.0)):.2f}",
                }
            )
    return ruta_csv
