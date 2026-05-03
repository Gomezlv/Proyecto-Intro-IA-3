from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Set, Tuple

from utils import Regla


@dataclass(frozen=True)
class ResultadoInferencia:
    exito: bool
    objetivo: str
    hechos_finales: Set[str]
    traza: List[str]


def ejecutar_inferencia(hechos_iniciales: Set[str], objetivo: str, reglas: List[Regla]) -> ResultadoInferencia:
    """
    Motor de inferencia por encadenamiento hacia adelante (Forward Chaining).

    Flujo (según enunciado):
    - Inicializa memoria de trabajo con hechos iniciales
    - Itera reglas hasta alcanzar punto fijo
    - Si infiere el objetivo, termina con éxito
    - Si no hay cambios en una pasada completa, termina con fracaso
    - Registra una traza ordenada de reglas disparadas
    """
    objetivo = objetivo.strip()
    if not objetivo:
        raise ValueError("El objetivo no puede ser vacío.")

    memoria: Set[str] = {h.strip() for h in hechos_iniciales if h.strip()}
    traza: List[str] = []

    if objetivo in memoria:
        return ResultadoInferencia(True, objetivo, memoria, traza)

    # Tope de seguridad: en KB acíclica, el número de hechos nuevos inferibles es finito.
    # Usamos un límite conservador basado en reglas + hechos iniciales.
    max_iteraciones = max(1, len(reglas) + len(memoria) + 10)

    for _ in range(max_iteraciones):
        cambio = False
        for r in reglas:
            if set(r.antecedentes).issubset(memoria) and r.consecuente not in memoria:
                memoria.add(r.consecuente)
                traza.append(_formatear_disparo(r.antecedentes, r.consecuente))
                cambio = True
                if r.consecuente == objetivo:
                    return ResultadoInferencia(True, objetivo, memoria, traza)
        if not cambio:
            return ResultadoInferencia(False, objetivo, memoria, traza)

    # Si se llega aquí, algo anda mal (p. ej. KB cíclica o validación omitida).
    raise RuntimeError(
        "Prevención de loop infinito activada: se excedió el máximo de iteraciones. "
        "Verifique que la KB sea acíclica y que las validaciones estén habilitadas."
    )


def _formatear_disparo(antecedentes: Iterable[str], consecuente: str) -> str:
    ant = " + ".join(antecedentes)
    return f"{ant} -> {consecuente}"

