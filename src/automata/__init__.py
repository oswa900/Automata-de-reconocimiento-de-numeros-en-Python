"""Paquete principal del Autómata Finito Determinista (AFD) para reconocimiento numérico."""

from .dfa import NumberDFA, EvaluationResult, TraceStep, TokenMatch

__all__ = ["NumberDFA", "EvaluationResult", "TraceStep", "TokenMatch"]
