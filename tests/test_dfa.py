"""Pruebas unitarias para el Autómata Finito Determinista (NumberDFA)."""

import pytest

from src.automata.dfa import NumberDFA, NumberType


@pytest.fixture
def dfa() -> NumberDFA:
    return NumberDFA()


@pytest.mark.parametrize(
    "text,expected_type",
    [
        ("0", NumberType.ENTERO),
        ("42", NumberType.ENTERO),
        ("-7", NumberType.ENTERO),
        ("+1024", NumberType.ENTERO),
        ("0.0", NumberType.DECIMAL),
        ("-3.14159", NumberType.DECIMAL),
        (".5", NumberType.DECIMAL),
        ("5.", NumberType.DECIMAL),
        ("1e10", NumberType.CIENTIFICO),
        ("1.23e-4", NumberType.CIENTIFICO),
        ("-0.5E+3", NumberType.CIENTIFICO),
        ("0b1010", NumberType.BINARIO),
        ("0B11110000", NumberType.BINARIO),
        ("0o755", NumberType.OCTAL),
        ("0O123", NumberType.OCTAL),
        ("0x1A3F", NumberType.HEXADECIMAL),
        ("0XdeadBEEF", NumberType.HEXADECIMAL),
    ],
)
def test_valid_numbers(dfa: NumberDFA, text: str, expected_type: NumberType) -> None:
    res = dfa.evaluate(text)
    assert res.accepted is True
    assert res.number_type == expected_type
    assert len(res.trace) == len(text)


@pytest.mark.parametrize(
    "text",
    [
        "",
        "+",
        "-",
        ".",
        "12.3.4",
        "1e",
        "1e+",
        "0b",
        "0b102",
        "0o89",
        "0x",
        "0xGHI",
        "--5",
        "abc",
    ],
)
def test_invalid_numbers(dfa: NumberDFA, text: str) -> None:
    res = dfa.evaluate(text)
    assert res.accepted is False
    assert res.number_type == NumberType.INVALIDO
    assert res.error_reason is not None


def test_scan_text(dfa: NumberDFA) -> None:
    text = "Valores: 42, -3.14, 0xFF y error123"
    matches = dfa.scan_text(text)
    assert [m.lexeme for m in matches] == ["Valores", "42", "-3.14", "0xFF", "y", "error123"]
    assert matches[0].lexeme == "Valores"
    assert matches[0].result.accepted is False
    assert matches[1].result.number_type == NumberType.ENTERO
    assert matches[2].result.number_type == NumberType.DECIMAL
    assert matches[3].result.number_type == NumberType.HEXADECIMAL
    assert matches[4].result.accepted is False
    assert matches[5].result.accepted is False
    assert matches[3].start == text.index("0xFF")


def test_exports(dfa: NumberDFA) -> None:
    assert "stateDiagram-v2" in dfa.to_mermaid()
    assert "digraph NumberDFA" in dfa.to_dot()
