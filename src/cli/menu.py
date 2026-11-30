"""Menú interactivo profesional en consola para el AFD de reconocimiento numérico."""

from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import List

from src.automata.dfa import EvaluationResult, NumberDFA


class Colors:
    """Códigos ANSI para dar formato visual en terminal."""

    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    CYAN = "\033[96m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    MAGENTA = "\033[95m"
    BLUE = "\033[94m"


def _enable_windows_ansi() -> None:
    if os.name == "nt":
        os.system("")


class InteractiveMenu:
    """Controlador del menú interactivo del Autómata Finito Determinista."""

    def __init__(self) -> None:
        _enable_windows_ansi()
        self.dfa = NumberDFA()

    def _print_header(self) -> None:
        print(f"\n{Colors.CYAN}{Colors.BOLD}╔══════════════════════════════════════════════════════════════╗")
        print("║     AUTÓMATA FINITO DETERMINISTA — RECONOCIMIENTO NUMÉRICO   ║")
        print("║   Enteros · Decimales · Científicos · Bin · Oct · Hex        ║")
        print(f"╚══════════════════════════════════════════════════════════════╝{Colors.RESET}")

    def _print_menu(self) -> None:
        print(f"\n{Colors.BOLD}Menú Principal:{Colors.RESET}")
        print(f"  {Colors.CYAN}[1]{Colors.RESET} Evaluar cadena (con traza paso a paso)")
        print(f"  {Colors.CYAN}[2]{Colors.RESET} Evaluación por lotes (múltiples entradas o archivo .txt)")
        print(f"  {Colors.CYAN}[3]{Colors.RESET} Modo Escáner / Tokenizador de texto libre")
        print(f"  {Colors.CYAN}[4]{Colors.RESET} Inspeccionar 5-tupla formal (Q, Σ, δ, q0, F)")
        print(f"  {Colors.CYAN}[5]{Colors.RESET} Exportar diagrama de estados (Mermaid / DOT)")
        print(f"  {Colors.CYAN}[6]{Colors.RESET} Ejecutar batería de casos de prueba")
        print(f"  {Colors.RED}[0]{Colors.RESET} Salir")

    def _print_result(self, res: EvaluationResult, show_trace: bool = True) -> None:
        status = (
            f"{Colors.GREEN}✔ ACEPTADA{Colors.RESET}"
            if res.accepted
            else f"{Colors.RED}✘ RECHAZADA{Colors.RESET}"
        )
        print(f"\n  Entrada     : {Colors.BOLD}{res.input_str!r}{Colors.RESET}")
        print(f"  Estado      : {status}")
        print(f"  Clasificación: {Colors.YELLOW}{res.number_type.value}{Colors.RESET}")
        print(f"  Estado final: {Colors.MAGENTA}{res.final_state}{Colors.RESET}")
        if res.error_reason:
            print(f"  Detalle     : {Colors.RED}{res.error_reason}{Colors.RESET}")

        if show_trace and res.trace:
            print(f"\n  {Colors.BOLD}Traza de transiciones δ(q, σ) -> q':{Colors.RESET}")
            print(f"  {'Paso':<5} {'Carácter':<10} {'Símbolo Σ':<14} {'Origen':<14} {'Destino':<14}")
            print("  " + "-" * 60)
            for step in res.trace:
                print(
                    f"  {step.step_index:<5} {step.char!r:<10} "
                    f"{step.symbol_class:<14} {step.from_state:<14} {step.to_state:<14}"
                )

    def handle_single_eval(self) -> None:
        print(f"\n{Colors.BLUE}── Evaluación Individual ──{Colors.RESET}")
        text = input("Ingresa la cadena a evaluar: ").strip()
        res = self.dfa.evaluate(text)
        self._print_result(res, show_trace=True)

    def handle_batch_eval(self) -> None:
        print(f"\n{Colors.BLUE}── Evaluación por Lotes ──{Colors.RESET}")
        print("  1) Ingresar cadenas separadas por coma (,)")
        print("  2) Leer desde archivo de texto (una cadena por línea)")
        sub = input("Elige una opción [1/2]: ").strip()

        items: List[str] = []
        if sub == "1":
            raw = input("Cadenas (ej: 42, -3.14, 1e-5, 0xFF, abc): ")
            items = [x.strip() for x in raw.split(",") if x.strip()]
        elif sub == "2":
            path_str = input("Ruta del archivo .txt: ").strip()
            path = Path(path_str)
            if not path.is_file():
                print(f"{Colors.RED}Archivo no encontrado: {path_str}{Colors.RESET}")
                return
            items = [
                line.strip()
                for line in path.read_text(encoding="utf-8").splitlines()
                if line.strip()
            ]
        else:
            print(f"{Colors.RED}Opción inválida.{Colors.RESET}")
            return

        if not items:
            print(f"{Colors.YELLOW}No se ingresaron cadenas.{Colors.RESET}")
            return

        print(f"\n  {'Cadena':<18} {'Resultado':<12} {'Tipo':<14} {'Estado Final'}")
        print("  " + "-" * 60)
        accepted_count = 0
        for item in items:
            res = self.dfa.evaluate(item)
            if res.accepted:
                accepted_count += 1
            badge = f"{Colors.GREEN}ACEPTADA{Colors.RESET}" if res.accepted else f"{Colors.RED}RECHAZADA{Colors.RESET}"
            print(f"  {item:<18} {badge:<21} {res.number_type.value:<14} {res.final_state}")
        print(f"\n  Resumen: {accepted_count}/{len(items)} cadenas aceptadas.")

    def handle_scanner(self) -> None:
        print(f"\n{Colors.BLUE}── Escáner / Tokenizador de Texto ──{Colors.RESET}")
        text = input("Ingresa una frase o expresión: ")
        matches = self.dfa.scan_text(text)
        if not matches:
            print(f"{Colors.YELLOW}No se encontraron tokens.{Colors.RESET}")
            return

        print(f"\n  {'Lexema':<18} {'Posición':<12} {'Válido':<10} {'Tipo'}")
        print("  " + "-" * 56)
        for m in matches:
            valid = f"{Colors.GREEN}SÍ{Colors.RESET}" if m.result.accepted else f"{Colors.RED}NO{Colors.RESET}"
            pos = f"[{m.start}:{m.end}]"
            print(f"  {m.lexeme:<18} {pos:<12} {valid:<19} {m.result.number_type.value}")

    def handle_inspect_dfa(self) -> None:
        print(f"\n{Colors.BLUE}── Definición Formal M = (Q, Σ, δ, q0, F) ──{Colors.RESET}")
        print(f"  {Colors.BOLD}q0 (Estado inicial):{Colors.RESET} {self.dfa.q0}")
        print(f"  {Colors.BOLD}Q (Estados, {len(self.dfa.states)}):{Colors.RESET} {', '.join(sorted(self.dfa.states))}")
        print(f"  {Colors.BOLD}F (Aceptación):{Colors.RESET}")
        for st, ntype in self.dfa.accepting_states.items():
            print(f"    - {st} -> {ntype.value}")
        print(f"  {Colors.BOLD}Σ (Categorías del alfabeto):{Colors.RESET}")
        for sym, desc in self.dfa.alphabet_descriptions.items():
            print(f"    - {sym:<12}: {desc}")
        print(f"  {Colors.BOLD}Total de transiciones explícitas δ:{Colors.RESET} {len(self.dfa.transitions)}")

    def handle_export(self) -> None:
        print(f"\n{Colors.BLUE}── Exportar Diagrama de Estados ──{Colors.RESET}")
        print("  1) Mermaid (.mmd)")
        print("  2) Graphviz DOT (.dot)")
        choice = input("Formato [1/2]: ").strip()
        if choice == "1":
            content = self.dfa.to_mermaid()
            out = Path("automata_diagram.mmd")
        elif choice == "2":
            content = self.dfa.to_dot()
            out = Path("automata_diagram.dot")
        else:
            print(f"{Colors.RED}Opción inválida.{Colors.RESET}")
            return
        out.write_text(content, encoding="utf-8")
        print(f"{Colors.GREEN}Diagrama exportado en: {out.resolve()}{Colors.RESET}")

    def handle_quick_tests(self) -> None:
        print(f"\n{Colors.BLUE}── Batería de Pruebas Rápidas ──{Colors.RESET}")
        cases = [
            ("0", True),
            ("-42", True),
            ("+3.1416", True),
            (".5", True),
            ("1.23e-4", True),
            ("0b10101", True),
            ("0o755", True),
            ("0x1A3F", True),
            ("12.3.4", False),
            ("0xGHI", False),
            ("1e", False),
            ("--5", False),
        ]
        passed = 0
        for text, expected in cases:
            res = self.dfa.evaluate(text)
            ok = res.accepted == expected
            if ok:
                passed += 1
            mark = f"{Colors.GREEN}PASS{Colors.RESET}" if ok else f"{Colors.RED}FAIL{Colors.RESET}"
            print(f"  [{mark}] {text:<12} -> {res.number_type.value}")
        print(f"\n  Resultado: {passed}/{len(cases)} pruebas exitosas.")

    def run(self) -> None:
        """Bucle principal del menú interactivo."""
        self._print_header()
        actions = {
            "1": self.handle_single_eval,
            "2": self.handle_batch_eval,
            "3": self.handle_scanner,
            "4": self.handle_inspect_dfa,
            "5": self.handle_export,
            "6": self.handle_quick_tests,
        }
        while True:
            self._print_menu()
            try:
                choice = input(f"\n{Colors.BOLD}Selecciona una opción:{Colors.RESET} ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nSaliendo...")
                sys.exit(0)

            if choice == "0":
                print(f"\n{Colors.CYAN}¡Hasta luego!{Colors.RESET}")
                break
            action = actions.get(choice)
            if action:
                action()
            else:
                print(f"{Colors.RED}Opción no válida. Intenta de nuevo.{Colors.RESET}")
