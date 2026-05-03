# Proyecto Aplicativo 3 — Motor de Inferencia (Forward Chaining)

Este proyecto implementa un **Motor de Inferencia de propósito general** basado en
**Encadenamiento hacia Adelante (Forward Chaining)** sobre una **Base de Conocimiento (KB)**
en forma de **Cláusulas de Horn** del dominio **médico**.

El sistema resuelve la consecuencia lógica:

\[
KB \models \alpha
\]

donde:
- **KB**: conjunto de reglas \((P_1 \wedge P_2 \wedge \dots \wedge P_n) \rightarrow Q\)
- **Hechos iniciales (Δ)**: síntomas observados en el paciente
- **Objetivo (α)**: hipótesis/diagnóstico que se desea verificar

## Estructura del proyecto

```
/project
│── main.py
│── motor_inferencia.py
│── kb.json
│── utils.py
│── tests.py
│── README.md
```

## Cómo ejecutar

- **Ejecutar modo interactivo**:

```bash
python main.py
```

- **Ejecutar pruebas**:

```bash
python tests.py
```

## Ejemplo de uso

Entrada (síntomas/hechos):
- `fiebre, tos, dificultad_respiratoria, dolor_toracico, escalofrios`

Objetivo:
- `dx_neumonia_bacteriana`

Salida esperada:
- Indica si el objetivo es derivable
- Muestra la **traza** (reglas disparadas en orden)
- Lista los **hechos finales** (memoria de trabajo)

## Algoritmo (Forward Chaining)

La función `ejecutar_inferencia(hechos_iniciales, objetivo, reglas)`:

1. **Inicializa** la memoria de trabajo con los hechos iniciales (set).
2. Repite iteraciones (pasadas sobre todas las reglas) hasta alcanzar **punto fijo**:
   - Para cada regla, verifica si sus antecedentes son subconjunto de los hechos conocidos.
   - Si el consecuente es nuevo, lo agrega, registra la activación en la **traza** y marca cambio.
3. **Termina con éxito** si en cualquier momento se infiere el objetivo.
4. **Termina con fracaso** si tras una pasada completa no se infiere ningún hecho nuevo.
5. Incluye un **tope de iteraciones** como prevención extra ante loops infinitos (por seguridad).

## Construcción de la KB (kb.json)

La KB está diseñada para cumplir las restricciones:
- **Solo reglas tipo Horn** (AND de antecedentes, único consecuente positivo).
- **Acíclica** (no hay ciclos).
- **Alcanzable**: no hay “islas”; las reglas pueden activarse desde hechos base (síntomas).
- **Encadenamiento real**: existen hechos intermedios y reutilización de hechos.
- **Dominio médico**.
- **Mínimo 50 reglas**.

### Niveles de conocimiento

La KB se estructura por niveles:
- **Nivel 1**: síntomas (hechos de entrada)
- **Nivel 2**: síndromes/condiciones intermedias (p. ej. `compromiso_respiratorio`)
- **Nivel 3**: enfermedades probables (p. ej. `neumonia_probable`)
- **Nivel 4**: diagnósticos finales (prefijo `dx_...`)

## Validaciones obligatorias implementadas

En `utils.py`:
- **Validación de JSON**: estructura, tipos, campos requeridos.
- **Detección de ciclos**: DFS sobre grafo de dependencias antecedente → consecuente.
- **Verificación de alcanzabilidad**: cierre hacia adelante desde “hechos base” (síntomas).
- **Prevención de loops infinitos**: tope conservador de iteraciones en el motor.

