from __future__ import annotations

from typing import Set

from motor_inferencia import ejecutar_inferencia
from utils import KBError, cargar_kb


def _parsear_hechos(entrada: str) -> Set[str]:
    # Entrada: "fiebre, tos, disnea" o "fiebre tos disnea" (tolerante)
    s = entrada.replace(",", " ").strip()
    if not s:
        return set()
    return {x.strip() for x in s.split() if x.strip()}


def main() -> None:
    try:
        reglas = cargar_kb("kb.json")
    except (OSError, KBError) as e:
        print(f"Error cargando/validando kb.json: {e}")
        raise SystemExit(1)

    print("=== Motor de Inferencia (Forward Chaining) ===")
    print("Ingresa síntomas/hechos iniciales (separados por coma o espacios).")
    hechos_in = _parsear_hechos(input("Hechos iniciales: "))
    objetivo = input("Objetivo (diagnóstico/hipótesis): ").strip()

    if not hechos_in:
        print("Advertencia: no ingresaste hechos iniciales (síntomas).")

    try:
        resultado = ejecutar_inferencia(hechos_in, objetivo, reglas)
    except Exception as e:
        print(f"Error durante la inferencia: {e}")
        raise SystemExit(2)

    print("\n=== Resultado ===")
    print(f"Objetivo: {resultado.objetivo}")
    print(f"¿Derivable? {'SI' if resultado.exito else 'NO'}")

    print("\n=== Traza de explicación (orden de inferencias) ===")
    if resultado.traza:
        for paso in resultado.traza:
            print(f"- {paso}")
    else:
        print("(sin inferencias; el objetivo ya estaba en los hechos o no hubo disparos)")

    print("\n=== Hechos finales (memoria de trabajo) ===")
    for h in sorted(resultado.hechos_finales):
        print(f"- {h}")


if __name__ == "__main__":
    main()

