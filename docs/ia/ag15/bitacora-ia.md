# HU-RC-21 · Bitácora de trabajo con IA

**13/12/2026 · Coordinación de Diego Schreiber · Base `9417af2`**

## Estado del equipo

En la consulta a GitHub, `main` estaba en `95cdc3d` con E1 y E2 integrados por los PR #10 y #11. No figuraba un PR abierto de AG-15. E3 estaba en `ag15/cristhian-compuertas` y E4–E5 se prepararon en `ag15/diego-reglas-bitacora`. Falta comprobar el conjunto integrado y registrar la aprobación humana. La decisión de solicitar cambios corresponde al borrador didáctico.

## Registro por tarea

### E1 · Especificación — Fernando Luque

El [archivo de Fernando](https://github.com/CristhianBravo865/rutacolca-ag08/blob/3ee04bd35e09cf46ab72fb2a4c82d422f6c34c14/specs/hu-rc-21/spec.md) conserva los tres escenarios iniciales y añade tres. A las 24 h se devuelven S/ 60.00 de S/ 120.00, el monto cero produce `ValueError` y un reembolso de S/ 300.00 no se deriva. Los seis escenarios tienen Dado, Cuando y Entonces. E3 informa una comprobación manual de los tres nuevos. Falta que Fernando confirme revisor, uso de IA, prompt, cambios a la propuesta, intervenciones y tiempo.

### E2 · Revisión y decisión — Giovani Mendoza

La [hoja de revisión](https://github.com/CristhianBravo865/rutacolca-ag08/blob/7e79157babc0d9aa1fe1d8109faf5a34aedabd25/docs/ia/ag15/revision-pr.md) registra la revisión humana de Giovani antes de P1. El subagente `p1-reviewer` recibió la especificación inicial, el borrador y sus pruebas sin la tabla humana. Modelo sin registrar. La sección 3 contiene el prompt y la respuesta íntegros. La instrucción final fue «Tarea: lista los defectos del PR con su línea y gravedad. No reescribas el código.»

Ambas revisiones identificaron seis defectos del código y una prueba que esperaba 50 % a 72 h. P1 añadió observaciones sobre el parámetro de correo, valores no finitos y casos sin cubrir. Omitió los identificadores de las compuertas. Giovani descartó como ruido las observaciones sobre las rutas didácticas y no registró falsos positivos técnicos. Conservó como crítico el uso de shell con entrada externa y clasificó la dependencia y la prueba incorrecta como altas.

**Decisión humana registrada en E2 — Solicitar cambios.** Ruff S602 y Bandit B602 señalan el mecanismo inseguro. Determinar que enviar correo excede la historia requiere revisar su alcance. La regla de cálculo puro de E4 exige eliminar el envío. Consta una segunda revisión asistida. Faltan el recuento de correcciones humanas y el tiempo de revisión.

### E3 · Implementación y compuertas — Cristhian Bravo

Según el [registro de Cristhian](https://github.com/CristhianBravo865/rutacolca-ag08/blob/10e9152d3e09db32a2ddbca9d6b3b0cec4066aa6/docs/ia/ag15/compuertas.md), usó Claude Code con Claude Opus 5.5. El prompt del borrador reconstruido fue «haz la función de reembolso para RutaColca». Los prompts de implementación, la persona revisora, sus intervenciones, el tiempo de desarrollo y la aceptación humana siguen sin documentarse.

| Tarea | Fallo inicial | Cambio registrado | Pruebas verdes |
|---|---|---|---|
| Porcentaje | Faltaba el módulo | Separar motivos y aplicar umbrales inclusivos de 72 y 24 h | 8 |
| Redondeo | S/ 60.125 sin cuantizar | Usar Decimal y ROUND_HALF_UP | 9 |
| Derivación | Faltaba la clave de supervisor | Comparar el reembolso con politica.LIMITE_AGENTE | 10 |
| Validación | Cinco entradas inválidas aceptadas | Comprobar monto, horas y motivos antes del cálculo | 15 |

Codex cotejó las dos salidas de E3 en Windows con Python 3.10.4. Los tiempos corresponden a ejecuciones directas de pytest. No se repitieron en esta rama documental.

| Evidencia | Pruebas de aceptación | Pruebas de IA | Cobertura | Complejidad máxima | Compuertas |
|---|---|---|---|---|---|
| [Borrador](https://github.com/CristhianBravo865/rutacolca-ag08/blob/10e9152d3e09db32a2ddbca9d6b3b0cec4066aa6/docs/ia/ag15/evidencias/salida-borrador.txt) | 7 pasan, 8 fallan en 0.28 s | 3/3 en 0.02 s | 94 % | 6 | 2/7 |
| [Solución](https://github.com/CristhianBravo865/rutacolca-ag08/blob/10e9152d3e09db32a2ddbca9d6b3b0cec4066aa6/docs/ia/ag15/evidencias/salida-implementacion.txt) | 15/15 en 0.05 s | Sin registro | 92 % | 6 | 7/7 |

La prueba de IA repetía el error de las 72 h. La cobertura mide líneas ejecutadas y la complejidad mide decisiones del código. Ninguna verifica el porcentaje correcto. Antes de integrar, revisar con Cristhian el uso compartido de `/tmp/cov.json` en `10e9152` y aislar el informe por ejecución para evitar resultados cruzados.

### E4 y E5 · Reglas y bitácora — Diego Schreiber

Herramienta usada en ambas tareas: Codex. Prompt de seguimiento literal: «Ya descargue los demas archivos revisa otra vez y has los commits pertinentes». La asignación interna de Diego en `cristhian.md` delimitó los dos entregables. No se dispuso del PDF en esta sesión.

- **E4.** Codex completó la plantilla del ZIP con seis reglas, el ciclo TDD y los dos comandos de aceptación en [AGENTS.md](../../../AGENTS.md), commit `f6a1f17`. La publicación fue posterior a E3. No se puede atribuir a estas reglas el resultado previo de la implementación.
- **E5.** Codex contrastó las ramas, los registros de P1 y las salidas de E3. Usó enlaces a los commits de origen porque los archivos de E1–E3 están en ramas distintas. La revisión y aceptación de Diego quedan pendientes para ambas tareas. Se registró una petición de seguimiento común. No hay mediciones de duración ni recuento confirmado de correcciones humanas por tarea.

## Métricas para el cierre

Se midieron aciertos, tiempos de pytest, cobertura, complejidad y compuertas. Para evaluar el esfuerzo de revisión, registrar por tarea los minutos desde la primera lectura hasta la decisión, los minutos de retrabajo y el número de propuestas devueltas para corrección. Los campos pendientes quedan sin valor hasta recibir los registros de cada responsable. Los tiempos de pytest y la cantidad de commits no permiten calcular el ahorro de trabajo humano.
