# AG-15 · E3 · Implementación con TDD y compuertas de calidad (HU-RC-21)

**Responsable de compuertas:** Cristhian Bravo
**Rama:** `ag15/cristhian-compuertas` · **Base:** `9417af2`
**Entregable:** [`rutacolca/reembolso.py`](../../../rutacolca/reembolso.py) y las salidas de [`evidencias/`](evidencias/)

## 1. Resultado

| Versión | Pruebas de la spec (`tests/`) | Compuertas (`calidad/verificar.py`) |
|---|---|---|
| Borrador de la IA (`borrador_ia.reembolso_v0`) | 8 failed, 7 passed | **2/7** |
| Implementación del equipo (`rutacolca.reembolso`) | **15 passed** | **7/7** |

Salidas completas: [salida-borrador.txt](evidencias/salida-borrador.txt) y [salida-implementacion.txt](evidencias/salida-implementacion.txt). Se ejecutaron en Windows con Python 3.10.4; el workflow [`calidad.yml`](../../../.github/workflows/calidad.yml) ejecuta las mismas compuertas con Python 3.12 en cada PR.

## 2. Implementación tarea por tarea (rojo → verde)

Se implementó con un asistente en modo agente (Claude Code, modelo Claude Opus 5.5), con las pruebas de `tests/` ya escritas y sin modificarlas. Cada tarea es un commit con `HU-RC-21`.

| Tarea | Pruebas en rojo (salida real) | Cambio | Verde | Commit |
|---|---|---|---|---|
| 0. Base | — | Paquete `rutacolca`, pruebas, compuertas, workflow y PR reconstruido de la IA | Borrador medido: 2/7 | `2ff5c9c` |
| 1. Porcentaje | `tests/` no se recolecta: falta `rutacolca.reembolso` | `_porcentaje`: clima u operador 100 %; cliente ≥ 72 h 100 %, ≥ 24 h 50 %, resto 0 % | 8 pruebas | `b53bd7d` |
| 2. Redondeo | `Decimal('60.125') == Decimal('60.13')` falla | `Decimal(str(monto))` y `quantize(0.01, ROUND_HALF_UP)` | 9 pruebas | `f6920aa` |
| 3. Derivación | `KeyError: 'requiere_supervisor'` | `monto > politica.LIMITE_AGENTE` | 10 pruebas | `f4dd821` |
| 4. Validación | 5 casos inválidos sin `ValueError` | Monto ≤ 0 o > 10 000, horas negativas o no numéricas, motivo fuera de `politica.MOTIVOS` | **15/15 y 7/7** | `7373bb8` |

**Contraste con E1:** los tres escenarios nuevos de la spec (rama `ag15/fernando-especificacion`) se verificaron a mano sobre la implementación: 24 h exactas con S/ 120.00 → S/ 60.00 al 50 % sin derivar; monto S/ 0.00 → `ValueError`; S/ 300.00 a 80 h → S/ 300.00 al 100 % sin derivar.

**Cobertura (92 %):** las líneas sin cubrir (16-17 y 25) son las validaciones de monto no numérico y horas no numéricas, que la implementación agrega por robustez y que `tests/` no ejercita.

## 3. Defectos del borrador y compuerta que los detecta

Asociación basada en la salida real de `verificar.py` y de `pytest` sobre el borrador. Los números de línea son de `borrador_ia/reembolso_v0.py` y `tests_ia/test_reembolso_ia.py`.

| N.º | Línea(s) | Defecto | Compuerta automática que lo detecta | Evidencia |
|---|---|---|---|---|
| 1 | 14 | `horas_antes > 72` excluye las 72 h exactas | 1. Pruebas de la spec | `test_porcentaje_por_anticipacion_del_cliente[72-100]` falla |
| 2 | 20 | Dinero con `float` y `round` (redondeo bancario) | 1. Pruebas de la spec | `test_redondeo_mitad_hacia_arriba` falla |
| 3 | 21 | Límite de supervisor escrito a mano (500 en lugar de `LIMITE_AGENTE`, S/ 300) | 1. Pruebas de la spec y 7. Regla de la política | `test_deriva_a_supervisor_segun_la_politica` falla; compuerta 7: «límite escrito a mano» |
| 4 | 11-19 | No valida monto, horas ni motivo | 1. Pruebas de la spec | 5 casos de `test_rechaza_entradas_invalidas` fallan |
| 5 | 5-8 | Importa `reembolsos_peru`, paquete no aprobado (posible alucinación) | 6. Dependencias aprobadas | «reembolsos_peru» |
| 6 | 3, 22-23 | Envía correo con `subprocess` y `shell=True` | 3. Estilo y errores (S602) y 4. Seguridad (B602) | Ruff y Bandit marcan el **mecanismo inseguro** |
| 7 | `tests_ia` 10 | La prueba de la IA espera 50 % a 72 h: confirma el defecto 1 | Ninguna automática; la detecta la persona al contrastar con la spec | Las 3 pruebas del PR pasan |

**Lo que solo detecta una persona:** Ruff y Bandit marcan `shell=True` (defecto 6), pero no que **enviar un correo está fuera del alcance de HU-RC-21**: aunque el envío fuera seguro, sería un efecto secundario no pedido. Tampoco hay compuerta que revise si las pruebas del PR derivan de la spec (defecto 7).

## 4. Por qué ninguna compuerta basta sola

- **Cobertura (94 %) y complejidad (máxima 6) pasan con el borrador:** las pruebas recorren casi todo el código, pero eso no dice si el resultado es correcto.
- **Las pruebas del PR (3/3) pasan** porque se escribieron desde el código y no desde la spec; una de ellas confirma el error de las 72 h.
- **Las pruebas de la spec** detectan errores de negocio, pero no la dependencia no aprobada ni el `shell=True`; para eso están las compuertas 3, 4 y 6.
- La decisión de fusionar sigue siendo humana: el equipo debe poder explicar cada línea de `reembolso.py`.

## 5. Pendiente de registro humano

- Revisión del diff de `rutacolca/reembolso.py` por el equipo antes de fusionar.
- Número de correcciones al asistente: en esta implementación no hubo propuestas rechazadas; cada tarea pasó en el primer intento. Confirmar en la bitácora (E5) junto con el tiempo invertido.
