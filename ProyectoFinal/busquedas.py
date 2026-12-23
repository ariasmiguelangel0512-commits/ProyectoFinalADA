"""Búsqueda lineal sobre lista doble y búsqueda binaria sobre arreglo ordenado."""

from __future__ import annotations

import math
import random
from typing import Any

from lista_doble import ListaDoblementeEnlazada
from merge_sort import clave_documento, merge_sort


def busqueda_lineal_lista(
    lista: ListaDoblementeEnlazada, documento: str
) -> tuple[dict[str, Any] | None, int]:
    """Ejecuta búsqueda lineal por documento sobre la lista doble contando pasos."""
    nodo, pasos = lista.buscar_por_documento(documento)
    if nodo is None:
        return None, pasos
    return nodo.cliente, pasos


def busqueda_binaria_arreglo(
    arreglo_ordenado: list[dict[str, Any]],
    clave_objetivo: str,
    campo: str = "documento",
) -> tuple[dict[str, Any] | None, int]:
    """Búsqueda binaria (Divide y Vencerás) sobre arreglo previamente ordenado."""
    objetivo = clave_objetivo.strip()
    inicio = 0
    fin = len(arreglo_ordenado) - 1
    pasos = 0

    while inicio <= fin:
        pasos += 1
        medio = (inicio + fin) // 2
        valor_medio = str(arreglo_ordenado[medio][campo])

        if valor_medio == objetivo:
            return arreglo_ordenado[medio], pasos
        if valor_medio < objetivo:
            inicio = medio + 1
        else:
            fin = medio - 1

    return None, pasos


def ejecutar_experimento_comparativo(
    tamanos: list[int] | None = None,
    ensayos_por_tamano: int = 30,
    semilla: int = 2724,
) -> list[dict[str, Any]]:
    """Compara empíricamente pasos medidos vs n y log2(n) para ambos algoritmos."""
    if tamanos is None:
        tamanos = [10, 25, 50, 100, 250, 500, 1000]

    rng = random.Random(semilla)
    resultados: list[dict[str, Any]] = []

    for n in tamanos:
        lista_doble = ListaDoblementeEnlazada()
        documentos: list[str] = []
        for idx in range(n):
            doc = f"{1000000000 + idx * 17}"
            documentos.append(doc)
            lista_doble.insertar_al_final(
                {
                    "id": idx + 1,
                    "documento": doc,
                    "nombres": f"Cliente{idx + 1}",
                    "apellidos": "Prueba",
                    "correo": f"c{idx + 1}@univalle.edu.co",
                    "telefono": "3000000000",
                    "fecha_registro": "2026-01-01",
                    "cuentas": [],
                    "saldo_total": 0.0,
                }
            )

        arreglo_ordenado = merge_sort(lista_doble.a_arreglo(), clave_documento)

        pasos_lin_prom = 0
        pasos_bin_prom = 0
        pasos_lin_peor = 0
        pasos_bin_peor = 0

        for _ in range(ensayos_por_tamano):
            doc_elegido = rng.choice(documentos)
            _, pl = busqueda_lineal_lista(lista_doble, doc_elegido)
            _, pb = busqueda_binaria_arreglo(arreglo_ordenado, doc_elegido)
            pasos_lin_prom += pl
            pasos_bin_prom += pb
            if pl > pasos_lin_peor:
                pasos_lin_peor = pl
            if pb > pasos_bin_peor:
                pasos_bin_peor = pb

        # Peor caso real: elemento inexistente
        _, pl_miss = busqueda_lineal_lista(lista_doble, "9999999999")
        _, pb_miss = busqueda_binaria_arreglo(arreglo_ordenado, "9999999999")

        resultados.append(
            {
                "n": n,
                "log2_n": round(math.log2(n), 2),
                "ceil_log2_n": math.ceil(math.log2(n + 1)),
                "lineal_prom": round(pasos_lin_prom / ensayos_por_tamano, 2),
                "lineal_peor": max(pasos_lin_peor, pl_miss),
                "binaria_prom": round(pasos_bin_prom / ensayos_por_tamano, 2),
                "binaria_peor": max(pasos_bin_peor, pb_miss),
            }
        )

    return resultados
