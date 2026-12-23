# Proyecto Final ADA — Banco UV: análisis y estructuras

**Universidad del Valle — Seccional Zarzal**  
**Programa:** Tecnología en Desarrollo de Software — Ficha 2724  
**Integrantes:**
- Miguel Ángel Arias Arango (202561252)
- Laura Sofía Rodríguez (202561289)

**Asignatura:** Análisis y Diseño de Algoritmos (ADA)  
**Fecha:** 20 de diciembre de 2026

> **Nota de alcance:** No se incluye la bonificación opcional de depósito/retiro con historial de movimientos, según la solicitud del equipo.

## Estructura del proyecto

```text
proyecto_banco_uv/
├── README.md
├── main.py                      # Menú principal interactivo en consola
├── lista_doble.py               # Nodos y lista doblemente enlazada
├── busquedas.py                 # Búsqueda lineal y binaria con medición de pasos
├── merge_sort.py                # Merge Sort propio (sin sorted/list.sort) + exportador CSV
├── db/
│   ├── schema.sql               # Esquema SQLite (clientes y cuentas AHORROS/CORRIENTE)
│   ├── crear_bd.py              # Script generador de banco.db (60 clientes iniciales)
│   └── banco.db                 # Base de datos lista para usar
├── salida/
│   └── clientes_ordenados.csv   # Resultado del ordenamiento Merge Sort
└── informe.pdf                  # Informe teórico y evidencia empírica
```

## Requisitos

- Python 3.9 o superior (usa únicamente biblioteca estándar: `sqlite3`, `csv`, `math`, `random`, `os`, `datetime`).
- No requiere instalar paquetes adicionales.

## Ejecución

### Windows (PowerShell o CMD)

```powershell
cd proyecto_banco_uv
python db\crear_bd.py
python main.py
```

### macOS / Linux

```bash
cd proyecto_banco_uv
python3 db/crear_bd.py
python3 main.py
```

> Si ya existe `db/banco.db`, puedes omitir `crear_bd.py` y ejecutar directamente `main.py` (también puedes regenerar la base desde la opción `1` del menú).

## Checklist de entrega

- [x] El proyecto se ejecuta desde el README sin pasos ocultos.
- [x] Existe SQLite con clientes y cuentas `AHORROS`/`CORRIENTE`.
- [x] La lista doble recorre adelante y atrás.
- [x] Se puede agregar un nodo (cliente) desde teclado.
- [x] Se puede consultar un nodo específico.
- [x] La eliminación pide confirmación y respeta la respuesta del usuario.
- [x] Búsqueda lineal implementada y reporta pasos.
- [x] Búsqueda binaria implementada sobre datos ordenados y reporta pasos.
- [x] Merge Sort propio (sin `sorted`/`list.sort`) + CSV generado.
- [x] Informe con tabla Big O / Ω / Θ y Teorema Maestro donde aplique.
- [x] Capturas o salida de consola adjuntas en el informe.
- [x] Nombres de integrantes y códigos en la portada del informe.
- [x] Video de sustentación realizado y completado por el equipo.
