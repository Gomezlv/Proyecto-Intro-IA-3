import json
from dataclasses import dataclass
from typing import Any, Dict, Iterable, List, Set, Tuple


@dataclass(frozen=True)
class Regla:
    antecedentes: Tuple[str, ...]
    consecuente: str


class KBError(ValueError):
    pass


def cargar_kb(path: str) -> List[Regla]:
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return validar_y_normalizar_kb(data)


def validar_y_normalizar_kb(data: Any) -> List[Regla]:
    if not isinstance(data, list):
        raise KBError("La KB debe ser una lista de reglas (JSON array).")

    reglas: List[Regla] = []
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise KBError(f"Regla #{i}: debe ser un objeto JSON.")
        if "antecedentes" not in item or "consecuente" not in item:
            raise KBError(f"Regla #{i}: faltan claves 'antecedentes' y/o 'consecuente'.")

        ant = item["antecedentes"]
        cons = item["consecuente"]

        if not isinstance(ant, list) or not all(isinstance(x, str) for x in ant):
            raise KBError(f"Regla #{i}: 'antecedentes' debe ser lista de strings.")
        if not isinstance(cons, str):
            raise KBError(f"Regla #{i}: 'consecuente' debe ser string.")

        ant_norm = tuple(x.strip() for x in ant if x.strip())
        cons_norm = cons.strip()

        if not ant_norm:
            raise KBError(f"Regla #{i}: 'antecedentes' no puede estar vacío.")
        if not cons_norm:
            raise KBError(f"Regla #{i}: 'consecuente' no puede estar vacío.")
        if cons_norm in ant_norm:
            raise KBError(f"Regla #{i}: auto-ciclo directo (consecuente en antecedentes).")

        reglas.append(Regla(antecedentes=ant_norm, consecuente=cons_norm))

    if len(reglas) < 50:
        raise KBError(f"La KB debe tener mínimo 50 reglas. Tiene {len(reglas)}.")

    _validar_aciclicidad(reglas)
    _validar_alcanzabilidad(reglas)
    return reglas


def _validar_aciclicidad(reglas: List[Regla]) -> None:
    # Grafo dirigido: antecedente -> consecuente (dependencia)
    grafo: Dict[str, Set[str]] = {}
    nodos: Set[str] = set()
    for r in reglas:
        nodos.add(r.consecuente)
        for a in r.antecedentes:
            nodos.add(a)
            grafo.setdefault(a, set()).add(r.consecuente)
        grafo.setdefault(r.consecuente, set())

    visit: Dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

    def dfs(u: str, stack: List[str]) -> None:
        visit[u] = 1
        stack.append(u)
        for v in grafo.get(u, ()):
            st = visit.get(v, 0)
            if st == 0:
                dfs(v, stack)
            elif st == 1:
                # reconstruir ciclo
                if v in stack:
                    idx = stack.index(v)
                    ciclo = stack[idx:] + [v]
                    raise KBError("Se detectó un ciclo en la KB: " + " -> ".join(ciclo))
                raise KBError("Se detectó un ciclo en la KB.")
        stack.pop()
        visit[u] = 2

    for n in nodos:
        if visit.get(n, 0) == 0:
            dfs(n, [])


def _validar_alcanzabilidad(reglas: List[Regla]) -> None:
    # Hechos base: aquellos que jamás aparecen como consecuente (típicamente síntomas de entrada).
    consecuentes = {r.consecuente for r in reglas}
    antecedentes = {a for r in reglas for a in r.antecedentes}
    hechos_base = antecedentes - consecuentes

    if not hechos_base:
        raise KBError("No se encontraron hechos base (síntomas): la KB no es alcanzable desde entrada.")

    alcanzables: Set[str] = set(hechos_base)
    cambiado = True
    # Cierre hacia adelante desde hechos base (independiente de un paciente específico).
    while cambiado:
        cambiado = False
        for r in reglas:
            if set(r.antecedentes).issubset(alcanzables) and r.consecuente not in alcanzables:
                alcanzables.add(r.consecuente)
                cambiado = True

    # Regla alcanzable: todos sus antecedentes deben ser alcanzables desde hechos base.
    inalcanzables = []
    for i, r in enumerate(reglas):
        if not set(r.antecedentes).issubset(alcanzables):
            faltan = sorted(set(r.antecedentes) - alcanzables)
            inalcanzables.append((i, r, faltan))

    if inalcanzables:
        i, r, faltan = inalcanzables[0]
        raise KBError(
            "Se detectaron reglas no alcanzables. "
            f"Ejemplo: regla #{i} requiere antecedentes inalcanzables: {faltan}. "
            "Esto viola la restricción de alcanzabilidad."
        )


def todos_los_simbolos(reglas: Iterable[Regla]) -> Set[str]:
    s: Set[str] = set()
    for r in reglas:
        s.add(r.consecuente)
        s.update(r.antecedentes)
    return s

