# Autómata Finito Determinista (AFD) — Reconocimiento Numérico en Python

[![CI](https://github.com/oswa900/Automata-de-reconocimiento-de-numeros-en-Python/actions/workflows/ci.yml/badge.svg)](https://github.com/oswa900/Automata-de-reconocimiento-de-numeros-en-Python/actions/workflows/ci.yml)

Implementación profesional de un **Autómata Finito Determinista (AFD)** definido formalmente como $M = (Q, \Sigma, \delta, q_0, F)$ para reconocer, validar y clasificar expresiones numéricas en Python, acompañado de un **menú interactivo en consola**, trazabilidad paso a paso, escáner de texto y exportación de diagramas.

## Características

- **Reconocimiento multipatrón**:
  - **Enteros** con signo opcional (`0`, `42`, `-7`, `+1024`)
  - **Decimales / Punto flotante** (`3.14`, `-0.5`, `.5`, `5.`)
  - **Notación científica** (`1e10`, `1.23e-4`, `-0.5E+3`)
  - **Binarios** (`0b1010`), **Octales** (`0o755`) y **Hexadecimales** (`0x1A3F`)
- **Menú interactivo en consola**:
  1. Evaluación individual con **traza paso a paso** $\delta(q, \sigma) \to q'$
  2. Evaluación por lotes (entrada directa o archivo `.txt`)
  3. Modo **Escáner / Tokenizador** de texto libre
  4. Inspección de la **5-tupla formal** $(Q, \Sigma, \delta, q_0, F)$
  5. Exportación del diagrama de estados a **Mermaid** (`.mmd`) o **Graphviz DOT** (`.dot`)
  6. Batería de pruebas rápidas integrada

## Estructura del Proyecto

```text
Automata-de-reconocimiento-de-numeros-en-Python/
├── main.py                  # Punto de entrada del menú interactivo
├── requirements.txt         # Dependencias (pytest para pruebas)
├── src/
│   ├── automata/
│   │   ├── __init__.py
│   │   └── dfa.py           # Motor formal del AFD, traza, escáner y exportadores
│   └── cli/
│       ├── __init__.py
│       └── menu.py          # Interfaz de usuario en consola
└── tests/
    └── test_dfa.py          # Suite de pruebas unitarias con pytest
```

## Uso

Ejecuta el menú interactivo directamente con Python 3.9+ (sin dependencias externas obligatorias):

```bash
python main.py
```

### Ejecutar pruebas unitarias

```bash
pip install -r requirements.txt
pytest -v
```
