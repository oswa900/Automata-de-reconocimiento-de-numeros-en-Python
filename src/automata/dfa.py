"""Motor formal de Autómata Finito Determinista (AFD) para reconocimiento de números.

Define la 5-tupla formal M = (Q, Σ, δ, q0, F) capaz de reconocer y clasificar:
- Enteros (con signo opcional)
- Decimales / Punto flotante (incluyendo .5 y 5.)
- Notación científica (e.g., 1.23e-4, +5E10)
- Binarios (0b...), Octales (0o...) y Hexadecimales (0x...)
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set, Tuple


class NumberType(str, Enum):
    """Clasificación semántica del número reconocido."""

    ENTERO = "ENTERO"
    DECIMAL = "DECIMAL"
    CIENTIFICO = "CIENTIFICO"
    BINARIO = "BINARIO"
    OCTAL = "OCTAL"
    HEXADECIMAL = "HEXADECIMAL"
    INVALIDO = "INVALIDO"


@dataclass(frozen=True)
class TraceStep:
    """Representa un paso individual en la traza de ejecución del AFD."""

    step_index: int
    char: str
    symbol_class: str
    from_state: str
    to_state: str


@dataclass
class EvaluationResult:
    """Resultado completo de evaluar una cadena en el AFD."""

    input_str: str
    accepted: bool
    number_type: NumberType
    final_state: str
    trace: List[TraceStep] = field(default_factory=list)
    error_reason: Optional[str] = None


@dataclass
class TokenMatch:
    """Representa un token numérico extraído de un texto."""

    lexeme: str
    start: int
    end: int
    result: EvaluationResult


class NumberDFA:
    """Autómata Finito Determinista (AFD) para reconocimiento numérico."""

    DEAD_STATE = "q_dead"

    def __init__(self) -> None:
        self.q0: str = "q0"
        self.accepting_states: Dict[str, NumberType] = {
            "q_zero": NumberType.ENTERO,
            "q_int": NumberType.ENTERO,
            "q_dec": NumberType.DECIMAL,
            "q_exp_int": NumberType.CIENTIFICO,
            "q_bin": NumberType.BINARIO,
            "q_oct": NumberType.OCTAL,
            "q_hex": NumberType.HEXADECIMAL,
        }
        self.states: Set[str] = {
            "q0",
            "q_sign",
            "q_zero",
            "q_int",
            "q_dot_only",
            "q_dec",
            "q_exp",
            "q_exp_sign",
            "q_exp_int",
            "q_bin_prefix",
            "q_bin",
            "q_oct_prefix",
            "q_oct",
            "q_hex_prefix",
            "q_hex",
            self.DEAD_STATE,
        }
        self.alphabet_descriptions: Dict[str, str] = {
            "SIGN": "+ | -",
            "ZERO": "0",
            "DIGIT_1_7": "1..7",
            "DIGIT_8_9": "8..9",
            "DOT": ".",
            "EXP": "e | E",
            "BIN_PREFIX": "b | B",
            "OCT_PREFIX": "o | O",
            "HEX_PREFIX": "x | X",
            "HEX_LETTER": "a..f | A..F (excepto e/E)",
            "OTHER": "Cualquier otro carácter",
        }
        self.transitions: Dict[Tuple[str, str], str] = self._build_transitions()

    def _build_transitions(self) -> Dict[Tuple[str, str], str]:
        """Construye la tabla de transiciones δ(q, σ) -> q'."""
        t: Dict[Tuple[str, str], str] = {}

        # Desde q0 (estado inicial)
        t[("q0", "SIGN")] = "q_sign"
        t[("q0", "ZERO")] = "q_zero"
        t[("q0", "DIGIT_1_7")] = "q_int"
        t[("q0", "DIGIT_8_9")] = "q_int"
        t[("q0", "DOT")] = "q_dot_only"

        # Desde q_sign (tras + o -)
        t[("q_sign", "ZERO")] = "q_int"
        t[("q_sign", "DIGIT_1_7")] = "q_int"
        t[("q_sign", "DIGIT_8_9")] = "q_int"
        t[("q_sign", "DOT")] = "q_dot_only"

        # Desde q_zero (empezó con '0' sin signo: puede ser 0, decimal, o prefijo 0b/0o/0x)
        t[("q_zero", "ZERO")] = "q_int"
        t[("q_zero", "DIGIT_1_7")] = "q_int"
        t[("q_zero", "DIGIT_8_9")] = "q_int"
        t[("q_zero", "DOT")] = "q_dec"
        t[("q_zero", "EXP")] = "q_exp"
        t[("q_zero", "BIN_PREFIX")] = "q_bin_prefix"
        t[("q_zero", "OCT_PREFIX")] = "q_oct_prefix"
        t[("q_zero", "HEX_PREFIX")] = "q_hex_prefix"

        # Desde q_int (entero decimal)
        for sym in ("ZERO", "DIGIT_1_7", "DIGIT_8_9"):
            t[("q_int", sym)] = "q_int"
        t[("q_int", "DOT")] = "q_dec"
        t[("q_int", "EXP")] = "q_exp"

        # Desde q_dot_only (punto inicial sin dígitos previos, e.g. ".5")
        for sym in ("ZERO", "DIGIT_1_7", "DIGIT_8_9"):
            t[("q_dot_only", sym)] = "q_dec"

        # Desde q_dec (parte fraccionaria)
        for sym in ("ZERO", "DIGIT_1_7", "DIGIT_8_9"):
            t[("q_dec", sym)] = "q_dec"
        t[("q_dec", "EXP")] = "q_exp"

        # Desde q_exp (tras 'e' o 'E')
        t[("q_exp", "SIGN")] = "q_exp_sign"
        for sym in ("ZERO", "DIGIT_1_7", "DIGIT_8_9"):
            t[("q_exp", sym)] = "q_exp_int"

        # Desde q_exp_sign (tras signo del exponente)
        for sym in ("ZERO", "DIGIT_1_7", "DIGIT_8_9"):
            t[("q_exp_sign", sym)] = "q_exp_int"

        # Desde q_exp_int (dígitos del exponente)
        for sym in ("ZERO", "DIGIT_1_7", "DIGIT_8_9"):
            t[("q_exp_int", sym)] = "q_exp_int"

        # Binarios: 0b[01]+
        t[("q_bin_prefix", "ZERO")] = "q_bin"
        t[("q_bin_prefix", "ONE")] = "q_bin"
        t[("q_bin", "ZERO")] = "q_bin"
        t[("q_bin", "ONE")] = "q_bin"

        # Octales: 0o[0-7]+
        for sym in ("ZERO", "DIGIT_1_7"):
            t[("q_oct_prefix", sym)] = "q_oct"
            t[("q_oct", sym)] = "q_oct"

        # Hexadecimales: 0x[0-9a-fA-F]+
        for sym in ("ZERO", "DIGIT_1_7", "DIGIT_8_9", "HEX_LETTER", "EXP", "BIN_PREFIX"):
            t[("q_hex_prefix", sym)] = "q_hex"
            t[("q_hex", sym)] = "q_hex"

        return t

    @staticmethod
    def classify_char(char: str, state: str) -> str:
        """Clasifica un carácter en su símbolo del alfabeto Σ según contexto."""
        if char in "+-":
            return "SIGN"
        if char == "0":
            return "ZERO"
        if char == "1" and state in ("q_bin_prefix", "q_bin"):
            return "ONE"
        if "1" <= char <= "7":
            return "DIGIT_1_7"
        if "8" <= char <= "9":
            return "DIGIT_8_9"
        if char == ".":
            return "DOT"
        if char in "eE":
            return "EXP"
        if char in "bB":
            return "BIN_PREFIX"
        if char in "oO":
            return "OCT_PREFIX"
        if char in "xX":
            return "HEX_PREFIX"
        if char in "acdfACDF":
            return "HEX_LETTER"
        return "OTHER"

    def step(self, state: str, char: str) -> Tuple[str, str]:
        """Ejecuta una transición δ(state, char) -> (next_state, symbol_class)."""
        symbol_class = self.classify_char(char, state)
        if state == self.DEAD_STATE:
            return self.DEAD_STATE, symbol_class
        next_state = self.transitions.get((state, symbol_class), self.DEAD_STATE)
        return next_state, symbol_class

    def evaluate(self, text: str) -> EvaluationResult:
        """Evalúa una cadena completa y retorna el resultado con su traza."""
        if not text:
            return EvaluationResult(
                input_str=text,
                accepted=False,
                number_type=NumberType.INVALIDO,
                final_state=self.q0,
                trace=[],
                error_reason="Cadena vacía.",
            )

        current_state = self.q0
        trace: List[TraceStep] = []

        for idx, ch in enumerate(text, start=1):
            next_state, sym_class = self.step(current_state, ch)
            trace.append(
                TraceStep(
                    step_index=idx,
                    char=ch,
                    symbol_class=sym_class,
                    from_state=current_state,
                    to_state=next_state,
                )
            )
            current_state = next_state

        accepted = current_state in self.accepting_states
        num_type = (
            self.accepting_states[current_state]
            if accepted
            else NumberType.INVALIDO
        )
        error_reason = None
        if not accepted:
            if current_state == self.DEAD_STATE:
                error_reason = "Transición inválida hacia estado muerto (q_dead)."
            else:
                error_reason = (
                    f"La cadena terminó en estado no final '{current_state}'."
                )

        return EvaluationResult(
            input_str=text,
            accepted=accepted,
            number_type=num_type,
            final_state=current_state,
            trace=trace,
            error_reason=error_reason,
        )

    def scan_text(self, text: str) -> List[TokenMatch]:
        """Escanea un texto libre y evalúa cada token separado por espacios."""
        matches: List[TokenMatch] = []
        i = 0
        n = len(text)
        while i < n:
            if text[i].isspace():
                i += 1
                continue
            start = i
            while i < n and not text[i].isspace():
                i += 1
            lexeme = text[start:i]
            # Limpiar signos de puntuación finales comunes si no son parte de un decimal
            cleaned = lexeme.rstrip(",;:")
            if cleaned:
                res = self.evaluate(cleaned)
                matches.append(
                    TokenMatch(
                        lexeme=cleaned,
                        start=start,
                        end=start + len(cleaned),
                        result=res,
                    )
                )
        return matches

    def to_mermaid(self) -> str:
        """Genera una representación del autómata en formato Mermaid."""
        lines = ["stateDiagram-v2", f"    [*] --> {self.q0}"]
        grouped: Dict[Tuple[str, str], List[str]] = {}
        for (src, sym), dst in self.transitions.items():
            grouped.setdefault((src, dst), []).append(sym)
        for (src, dst), syms in grouped.items():
            label = ", ".join(syms)
            lines.append(f"    {src} --> {dst}: {label}")
        for acc in sorted(self.accepting_states):
            lines.append(f"    {acc} --> [*]")
        return "\n".join(lines)

    def to_dot(self) -> str:
        """Genera una representación del autómata en formato Graphviz DOT."""
        lines = [
            "digraph NumberDFA {",
            "    rankdir=LR;",
            '    node [shape=circle];',
        ]
        for acc in sorted(self.accepting_states):
            lines.append(f'    "{acc}" [shape=doublecircle];')
        grouped: Dict[Tuple[str, str], List[str]] = {}
        for (src, sym), dst in self.transitions.items():
            grouped.setdefault((src, dst), []).append(sym)
        for (src, dst), syms in grouped.items():
            label = ", ".join(syms)
            lines.append(f'    "{src}" -> "{dst}" [label="{label}"];')
        lines.append("}")
        return "\n".join(lines)
