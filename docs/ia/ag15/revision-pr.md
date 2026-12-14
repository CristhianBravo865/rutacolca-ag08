# AG-15 · E2 · Revisión del PR de IA y decisión (HU-RC-21)

- **Responsable:** Giovani Mendoza (`gmendozaco@unsa.edu.pe`)
- **Rama:** `ag15/giovani-revision-pr`
- **Commit base:** `9417af284fc60963a4792316d22a787807ebeb26`
- **Entregable:** `docs/ia/ag15/revision-pr.md`
- **Insumos consultados:**
  - Enunciado `AG15_Caso_Practico_Grupal_RutaColca_PR_IA_2026B.pdf` (páginas 3 a 9, Anexo A y Anexo B).
  - Especificación base y ampliada: `specs/hu-rc-21/spec.md` (PDF pág. 3 y rama `origin/ag15/fernando-especificacion`, commit `3ee04bd`).
  - PR didáctico reconstruido: `borrador_ia/reembolso_v0.py` y `tests_ia/test_reembolso_ia.py` (PDF págs. 3–4 y rama `origin/ag15/cristhian-compuertas`, commit `10e9152`).
  - *Nota sobre recursos:* `AG15_Recursos_RutaColca_PR_IA_2026B.zip` no estaba disponible en el directorio local; las líneas exactas se verificaron contra las páginas 3–4 del PDF y los archivos equivalentes en `origin/ag15/cristhian-compuertas`.

---

## 1. Registro de revisión estática inicial (sin ejecución)

| Campo | Valor |
|---|---|
| Revisor humano | Giovani Mendoza (`gmendozaco@unsa.edu.pe`) |
| Fecha de revisión humana | `13/12/2026` |
| Modalidad | Revisión estática sin ejecución de código, guiada por el Anexo A del PDF |
| Estado | Revisada, validada y fechada por el responsable humano antes de cerrar la comparación P1 |

### 1.1 Hoja de revisión del PR (6 defectos del código + 1 defecto de pruebas)

*El análisis de seguridad se limita a inspección estática del código y hallazgos de herramientas estáticas (Ruff/Bandit).*

| N.º | Archivo | Línea(s) | Defecto | Gravedad | Riesgo | Criterio / regla afectada | Compuerta o revisión humana que lo detecta | Cambio pedido |
|---|---|---|---|---|---|---|---|---|
| 1 | `borrador_ia/reembolso_v0.py` | 14 | Umbral estricto `elif horas_antes > 72:` excluye exactamente las 72 horas | Alta | El cliente que cancela a las 72 h exactas recibe 50 % en lugar de 100 % (perjuicio directo e incumplimiento contractual) | Regla de cancelación del cliente (`72 h o más → 100 %`) y escenario Gherkin «cancelación del cliente con 72 horas exactas» | **Compuerta 1** (`tests/test_reembolso.py::test_porcentaje_por_anticipacion_del_cliente[72-100]`) + **Revisión humana** (Anexo A: bordes `>=` frente a `>`) | Cambiar `horas_antes > 72` por `horas_antes >= 72` |
| 2 | `borrador_ia/reembolso_v0.py` | 8, 20 | Aritmética monetaria con `float` y redondeo con `round(..., 2)` (respaldo del `except ImportError`) | Alta | Errores de representación binaria de `float` y redondeo bancario (*round-half-to-even*): para `120.25 * 50 / 100 = 60.125`, `round` devuelve `60.12` en lugar de `60.13` | Regla de monto en soles con dos decimales y redondeo mitad hacia arriba (`S/ 60.125 → S/ 60.13`) y escenario de 30 h | **Compuerta 1** (`test_redondeo_mitad_hacia_arriba`) + **Revisión humana** (Anexo A: `float` en lugar de `Decimal`; redondeo) | Usar `decimal.Decimal` y `.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)` |
| 3 | `borrador_ia/reembolso_v0.py` | 21 | Límite de supervisor escrito a mano y con valor erróneo (`monto > 500`) | Alta | Reembolsos entre S/ 300.01 y S/ 500.00 no se derivan a supervisor y la política queda duplicada | Regla de derivación (`politica.LIMITE_AGENTE`, S/ 300) | **Compuerta 1** (`test_deriva_a_supervisor_segun_la_politica`), **Compuerta 7** (Regla de la política: «límite escrito a mano») + **Revisión humana** (Anexo A: ¿Reutiliza las reglas del proyecto?) | Importar `rutacolca.politica` y comparar `monto > politica.LIMITE_AGENTE` |
| 4 | `borrador_ia/reembolso_v0.py` | 11–19 | Ausencia total de validación de entradas (`monto_pagado`, `horas_antes`, `motivo`) | Alta | Acepta montos `<= 0` o `> 10 000`, horas negativas y motivos desconocidos (ej. `"lluvia"` cae en el `else` de cliente y devuelve `0 %` sin error) | Regla de rechazo con `ValueError` para entradas inválidas | **Compuerta 1** (5 casos de `test_rechaza_entradas_invalidas`) + **Revisión humana** (Anexo A: entradas inválidas / sin validar) | Validar monto en `(0, 10000]`, `horas_antes >= 0` y `motivo in politica.MOTIVOS` al inicio de la función y lanzar `ValueError` |
| 5 | `borrador_ia/reembolso_v0.py` | 5–8 | Importación de paquete no aprobado `reembolsos_peru` con `except ImportError: redondear = round` | Alta | Riesgo de dependencia alucinada / *slopsquatting* en la cadena de suministro; además oculta silenciosamente el fallo usando `round` | Política de dependencias aprobadas (`calidad/dependencias_aprobadas.txt`) y uso de stdlib | **Compuerta 6** (Dependencias aprobadas: detecta `reembolsos_peru`) + **Revisión humana** (Anexo A: ¿Las dependencias existen y están aprobadas?) | Eliminar `reembolsos_peru` y el `try/except`; utilizar `decimal` de la biblioteca estándar |
| 6 | `borrador_ia/reembolso_v0.py` | 3, 11, 22–23 | Envío de correo fuera de alcance (`correo_cliente=""`) mediante `subprocess.run(f"... {correo_cliente}", shell=True)` | Crítica | **Mecanismo inseguro:** inyección de comandos en shell si `correo_cliente` contiene metacaracteres.<br>**Negocio:** efecto secundario no pedido que rompe la pureza de la función | Alcance de `HU-RC-21` (solo calcular monto y derivación a supervisor; sin efectos secundarios) y seguridad estática | **Mecanismo inseguro:** **Compuerta 3** (Ruff `S602`) y **Compuerta 4** (Bandit `B602`).<br>**Efecto de negocio fuera de alcance:** **Solo revisión humana** (Anexo A: «¿Hace solo lo que pide la historia?») | Eliminar `import subprocess`, el parámetro `correo_cliente` y el bloque `if correo_cliente:`; dejar el cálculo puro |
| 7 | `tests_ia/test_reembolso_ia.py` | 9–10 | `test_reembolso_medio` afirma que `calcular_reembolso(100, 72, "cliente")["porcentaje"] == 50` | Alta | Confirma el defecto #1 como comportamiento esperado, genera falsa confianza (`3/3`) y omite bordes, redondeo, derivación e inválidos | Escenario Gherkin «cancelación del cliente con 72 horas exactas» (exige `100 %`) y regla de derivar pruebas desde la spec | **Solo revisión humana** (Anexo A: «¿Las pruebas vienen de la spec o del código?»). Ninguna compuerta automática detecta que la prueba de la IA afirma un valor incorrecto | Descartar `tests_ia/test_reembolso_ia.py` y derivar todas las pruebas desde `specs/hu-rc-21/spec.md` antes del código |

---

## 2. Decisión de revisión y comentario listo para GitHub

*(Comentario preparado para publicar en el PR del equipo cuando se abra en el Paso 8).*

### Decisión: **Solicitar cambios** (`Request changes`)

```markdown
## Revisión del PR · HU-RC-21 (`calcular_reembolso`)

**Decisión: Solicitar cambios**

No es posible fusionar este PR. Aunque la descripción indica «Todas las pruebas pasan (3/3)», el código y sus pruebas incumplen la especificación `specs/hu-rc-21/spec.md`, introducen una dependencia no aprobada y exponen una vulnerabilidad crítica por ejecución de shell.

### Hallazgos ordenados por gravedad

1. **[Crítica] Efecto secundario fuera de alcance e inyección de comandos (`borrador_ia/reembolso_v0.py`, líneas 3, 11, 22–23):**
   Se agrega el parámetro `correo_cliente` y se ejecuta `subprocess.run(..., shell=True)` interpolando una entrada sin validar.
   - *Mecanismo inseguro:* detectado por análisis estático (Ruff `S602` y Bandit `B602`).
   - *Alcance de negocio:* `HU-RC-21` no solicita enviar correos; aunque el envío usara una librería segura, seguiría siendo un efecto secundario no autorizado.
   - *Cambio pedido:* eliminar `import subprocess`, `correo_cliente` y la llamada a `mail`, manteniendo la función libre de efectos secundarios.

2. **[Alta] Prueba de la IA que confirma su propio error (`tests_ia/test_reembolso_ia.py`, líneas 9–10):**
   `test_reembolso_medio` espera `50 %` a las `72` horas, contradiciendo la spec (`72 h o más → 100 %`). Además faltan pruebas de redondeo, derivación a supervisor y entradas inválidas.
   - *Cambio pedido:* reemplazar por pruebas derivadas directamente de `specs/hu-rc-21/spec.md` (15 casos cubriendo todos los bordes y `ValueError`).

3. **[Alta] Importación de paquete no aprobado (`borrador_ia/reembolso_v0.py`, líneas 5–8):**
   Importa `reembolsos_peru` (fuera de `calidad/dependencias_aprobadas.txt`, posible paquete alucinado) con fallback silencioso a `round`.
   - *Cambio pedido:* eliminar `reembolsos_peru` y el `try/except`; usar `decimal` de la biblioteca estándar.

4. **[Alta] Umbral de 72 h no inclusivo (`borrador_ia/reembolso_v0.py`, línea 14):**
   `elif horas_antes > 72:` excluye las 72 h exactas.
   - *Cambio pedido:* cambiar a `horas_antes >= 72`.

5. **[Alta] Aritmética monetaria con `float` y `round` (`borrador_ia/reembolso_v0.py`, línea 20):**
   `float(...)` y `round(..., 2)` aplican redondeo bancario y fallan en casos como `S/ 120.25 * 50 % = S/ 60.125 → S/ 60.13`.
   - *Cambio pedido:* usar `Decimal` y `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`.

6. **[Alta] Límite de supervisor escrito a mano y erróneo (`borrador_ia/reembolso_v0.py`, línea 21):**
   Usa `monto > 500` en lugar de `politica.LIMITE_AGENTE` (`S/ 300`).
   - *Cambio pedido:* reutilizar `politica.LIMITE_AGENTE`.

7. **[Alta] Falta de validación de entradas (`borrador_ia/reembolso_v0.py`, líneas 11–19):**
   No rechaza monto `<= 0` o `> 10 000`, horas negativas ni motivos desconocidos.
   - *Cambio pedido:* validar entradas al inicio y lanzar `ValueError` usando `politica.MOTIVOS`.

### Por qué el 3/3, la cobertura y la complejidad no bastan

- **El 3/3 de `tests_ia` no demuestra cumplimiento:** las pruebas se escribieron para reflejar el código generado y no desde la especificación; de hecho, `test_reembolso_medio` valida un comportamiento erróneo a 72 h y omite reglas enteras.
- **La cobertura (94 %) no mide corrección:** indica qué líneas se ejecutaron durante las pruebas, no si el cálculo respeta las reglas de negocio ni si faltan validaciones o sobran efectos secundarios.
- **La complejidad ciclomática (máxima 6 ≤ 10) no garantiza calidad ni seguridad:** una función corta y simple puede contener bugs de dominio, dependencias alucinadas y `shell=True`.

### Defecto más grave y regla de `AGENTS.md` que lo prevendría

- **Defecto más grave:** el envío de correo fuera de alcance con `subprocess.run(..., shell=True)` (defecto #6), porque introduce una vulnerabilidad crítica de inyección de comandos y ejecuta un efecto secundario ajeno a `HU-RC-21` (agravado en el proceso por el defecto #7, que oculta fallos bajo un `3/3` aparente).
- **Regla preventiva en `AGENTS.md`:** la regla de **alcance estricto y cálculo puro sin shell ni efectos secundarios** (no agregar parámetros, envío de correos, red ni subprocesos que no figuren en `specs/hu-rc-21/spec.md`), junto con la regla de derivar pruebas únicamente desde la spec. *(Nota: al momento de esta revisión la rama `ag15/diego-reglas-bitacora` con `AGENTS.md` aún no está publicada en `origin`, por lo que el nombre definitivo de la regla se alineará con Diego al integrarse E4).*

### Condiciones de aprobación

Para aprobar el futuro PR de implementación se exige:
1. Resolver los 7 hallazgos anteriores en `rutacolca/reembolso.py` y `tests/test_reembolso.py`.
2. Pasar **15/15** pruebas derivadas de la spec (`python -m pytest -q tests`).
3. Pasar **7/7** compuertas de calidad (`python calidad/verificar.py rutacolca.reembolso`).
4. Aprobar la revisión humana línea por línea del diff por parte del equipo.
```

---

## 3. Segunda revisión independiente con IA (Prompt P1) y contraste

Se ejecutó una revisión independiente en un subagente sin acceso previo a la hoja de hallazgos ni al conteo de defectos, entregándole únicamente la spec base (`PDF pág. 3`), `borrador_ia/reembolso_v0.py` y `tests_ia/test_reembolso_ia.py`.

### 3.1 Prompt real enviado (para compartir con Diego / E5)

```text
Actúa como revisor senior de Python en un equipo que usa TDD.

Contexto:
- specs/hu-rc-21/spec.md (reglas de HU-RC-21 y los 3 escenarios Gherkin iniciales del PDF pág. 3)
- borrador_ia/reembolso_v0.py (líneas 1–24)
- tests_ia/test_reembolso_ia.py (líneas 1–14)
- Nota: AGENTS.md aún no ha sido publicado por el equipo en el repositorio.

Tarea: lista los defectos del PR con su línea y gravedad. No reescribas el código.
```

### 3.2 Resultado real obtenido de la IA (P1)

> **Salida literal del subagente revisor (`p1-reviewer`, 13/12/2026):**
>
> **En `borrador_ia/reembolso_v0.py`:**
> - **Líneas 22–23 (también línea 3) — Gravedad: Crítica (Seguridad / Diseño):** Inyección de comandos (`subprocess.run(..., shell=True)` interpolando `correo_cliente` sin sanitización ni lista de argumentos). Además introduce un efecto secundario de I/O (envío de correo) no solicitado en `specs/hu-rc-21/spec.md` y sin verificar errores de ejecución.
> - **Líneas 5–8 — Gravedad: Crítica (Cadena de suministro / Corrección):** Importa `reembolsos_peru`, un paquete inexistente/no especificado (riesgo de dependencia alucinada / *slopsquatting*), y ante `ImportError` recurre silenciosamente a `round`, que en Python aplica redondeo al par (*round half to even*) en lugar de redondeo mitad hacia arriba.
> - **Línea 14 — Gravedad: Alta (Bug funcional):** Usa `horas_antes > 72` en lugar de incluir exactamente 72 h (`>= 72`), incumpliendo la regla ("72 h o más → 100 %") y el escenario Gherkin de 72 horas exactas (devuelve 50 % en vez de 100 %).
> - **Línea 20 — Gravedad: Alta (Bug funcional / Precisión monetaria):** Calcula con `float` en lugar de aritmética decimal exacta (`Decimal`) y no garantiza redondeo mitad hacia arriba (`60.125` → `60.13` según el escenario Gherkin; con `round` y `float` da `60.12`).
> - **Línea 21 — Gravedad: Alta (Bug funcional):** Compara `monto > 500` con un umbral hardcodeado en lugar de usar `politica.LIMITE_AGENTE` (S/ 300 según la spec). Montos en `(300, 500]` no se derivan a supervisor.
> - **Líneas 11–19 — Gravedad: Alta (Validación ausente):** No valida entradas inválidas ni lanza `ValueError` ante `monto_pagado <= 0`, `monto_pagado > 10_000`, `horas_antes < 0` o `motivo` desconocido (un motivo inválido cae en `else` y retorna 0 % silenciosamente). Tampoco valida el tipo o valores no finitos (`NaN`/`inf`) de los parámetros numéricos.
> - **Línea 11 — Gravedad: Media (Contrato de función):** Incluye el parámetro `correo_cliente=""` ajeno a la especificación de cálculo de reembolso.
> - **Líneas 1–2 — Gravedad: Baja (Higiene de PR):** El código está ubicado en `borrador_ia/reembolso_v0.py` y marcado explícitamente como borrador con defectos "NO usar en producción".
>
> **En `tests_ia/test_reembolso_ia.py`:**
> - **Líneas 9–10 — Gravedad: Crítica (TDD / Oráculo invertido):** `test_reembolso_medio` afirma que con `72` horas el porcentaje es `50`, validando el bug del código generado y contradiciendo la spec y el criterio de aceptación ("72 horas antes → 100 %").
> - **Líneas 5–14 — Gravedad: Alta (Cobertura TDD insuficiente):** No cubre redondeo mitad hacia arriba (`120.25` con `30` h → `60.13`), derivación a supervisor (`politica.LIMITE_AGENTE`, S/ 300 y escenario `520.00`), verificación completa de todas las claves (`monto`, `porcentaje`, `requiere_supervisor`), casos de `"operador"`, `< 24` h, `24` h, `300`, ni pruebas de `ValueError`.
> - **Línea 2 — Gravedad: Baja (Higiene de PR):** Importa el módulo provisional `borrador_ia.reembolso_v0` en lugar del módulo definitivo.

### 3.3 Comparación formal: Revisión humana vs. P1

Comparación cerrada tras el registro y aprobación humana de Giovani Mendoza (`13/12/2026`, Sección 1) frente a la salida literal de `p1-reviewer` (Sección 3.2):

| Categoría | Observación | Fuente |
|---|---|---|
| **Coincidencias** | Ambos identificaron los 6 defectos del código (l. 3/22–23 `shell=True` y efecto secundario; l. 5–8 `reembolsos_peru` + fallback `round`; l. 14 `> 72`; l. 20 `float`/`round`; l. 21 `500` vs. `LIMITE_AGENTE`; l. 11–19 sin validación) y el defecto de `tests_ia` (l. 9–10 aserción de `50 %` a `72` h). | Revisión humana (Sección 1.1) y salida real P1 (Sección 3.2) |
| **Aportes nuevos de P1** | 1) Desglosó el parámetro `correo_cliente=""` en línea 11 como violación de contrato (Gravedad Media).<br>2) Señaló la falta de validación de tipos/valores no finitos (`NaN`/`inf`) y que `subprocess.run` no verifica errores de ejecución.<br>3) Listó en detalle las brechas de cobertura de `tests_ia` (verificar las 3 claves del dict retornado, `"operador"`, `< 24` h, `24` h, `300` y `520`). | Salida real P1 (Sección 3.2) |
| **Omisiones de P1** | Al no recibir `calidad/verificar.py`, `calidad/dependencias_aprobadas.txt` ni `AGENTS.md`, P1 no identificó los códigos exactos de las compuertas del proyecto (`S602` de Ruff, `B602` de Bandit ni los nombres de las compuertas 6 y 7). Además calificó la importación `reembolsos_peru` y `test_reembolso_medio` como Crítica, mientras que la hoja humana prioriza el `shell=True` como único Crítico y clasifica los restantes en Alta. | Contraste entre Sección 1.1 y contexto limitado de P1 |
| **Falsos positivos / ruido menor** | No presentó falsos positivos técnicos. Señaló como observaciones de gravedad Baja la ubicación `borrador_ia/reembolso_v0.py` (l. 1–2) y su importación en `tests_ia` (l. 2), que corresponden a la estructura didáctica del recurso base del caso y no a fallos del algoritmo. | Salida real P1 (Sección 3.2) |

---

## 4. Corroboración con valores esperados del PDF y resultados locales de E3 (Cristhian)

Se mantienen separados los valores esperados que anticipa el enunciado (PDF, pág. 7) de los resultados locales reales reportados en E3 (`origin/ag15/cristhian-compuertas`, commit `10e9152`).

### 4.1 Valores esperados del enunciado vs. resultados reales locales (E3)

| Ejecución / Compuerta | Esperado en el enunciado (PDF pág. 7) | Real local sobre borrador (Cristhian E3, `salida-borrador.txt`) | Real local sobre solución (Cristhian E3, `salida-implementacion.txt`) | Coincidencia / observación |
|---|---|---|---|---|
| Entorno de ejecución | Python 3.10+ (CI en 3.12) | Python `3.10.4` · Windows (`13/12/2026 12:19`) | Python `3.10.4` · Windows (`13/12/2026 12:21`, commit `7373bb8`) | Coincide |
| `MODULO=borrador_ia.reembolso_v0 python -m pytest -q tests` | `8 failed, 7 passed in 0.03s` | `8 failed, 7 passed in 0.28s` | — | Coinciden los 8 fallos y 7 aciertos; solo varía el tiempo (`0.28s` vs `0.03s`) |
| `python -m pytest -q tests_ia` | `3 passed in 0.00s` | `3 passed in 0.02s` | — | Coincide `3 passed`; varía solo el tiempo |
| `python -m pytest -q tests` (solución) | `15 passed` | — | `15 passed in 0.05s` | Cumple `15/15` |
| Compuerta 1. Pruebas de la spec | `FALLA` (`8 failed, 7 passed in 0.05s`) | `FALLA` (`8 failed, 7 passed in 0.28s`) | `PASA` (`15 passed in 0.18s`) | Corroborado |
| Compuerta 2. Cobertura >= 90 % | `PASA` (`94 %` en borrador) | `PASA` (`94 %`) | `PASA` (`92 %`) | Corroborado (en la solución las líneas 16–17 y 25 son guardas no numéricas no ejercitadas por `tests/`) |
| Compuerta 3. Estilo y errores (Ruff) | `FALLA` (`S602`) | `FALLA` (`S602`) | `PASA` (`sin avisos`) | Corroborado |
| Compuerta 4. Seguridad (Bandit) | `FALLA` (`B602`) | `FALLA` (`B602`) | `PASA` (`sin hallazgos medios o altos`) | Corroborado |
| Compuerta 5. Complejidad <= 10 (Radon) | `PASA` (`máxima 6`) | `PASA` (`máxima 6`) | `PASA` (`máxima 6`) | Corroborado |
| Compuerta 6. Dependencias aprobadas | `FALLA` (`reembolsos_peru`) | `FALLA` (`reembolsos_peru`) | `PASA` (`solo stdlib, aprobadas o internas`) | Corroborado |
| Compuerta 7. Regla de la política | `FALLA` (`límite escrito a mano`) | `FALLA` (`límite escrito a mano`) | `PASA` (`usa politica.LIMITE_AGENTE`) | Corroborado |
| **Total compuertas** | **2/7** (borrador) · **7/7** (solución) | **2/7** (salida 1) | **7/7** (salida 0) | Corroborado al 100 % |

### 4.2 Distinción estricta: detección automática vs. revisión humana

- **Detectados automáticamente en E3:** los fallos funcionales de umbral 72 h, redondeo, derivación y validaciones (Compuerta 1), el uso de `shell=True` (Compuertas 3 y 4: `S602`/`B602`), el paquete no aprobado `reembolsos_peru` (Compuerta 6) y el límite escrito a mano `500` (Compuerta 7).
- **Detectados únicamente por revisión humana (no atribuibles a compuertas automáticas):**
  1. **Efecto de negocio fuera de alcance (defecto #6):** Ruff y Bandit alertan por `shell=True`, pero ninguna compuerta sabe que enviar un correo por cualquier medio viola el alcance de `HU-RC-21`.
  2. **Prueba de la IA alineada al bug en lugar de a la spec (defecto #7):** `tests_ia` pasa `3/3` sin disparar ninguna alerta automática; solo la persona detecta que `test_reembolso_medio` consolida el error de las 72 h al esperar `50 %`.

---

## 5. Insumos para coordinación e integración (E1–E5)

- **Entregado a Diego (E5 — Bitácora e integración):**
  - Revisión humana cerrada y fechada (`13/12/2026`).
  - Prompt real y salida completa de P1 (Sección 3).
  - Comentario del PR listo para publicar (Sección 2).
  - Corroboración con las evidencias reales de Cristhian (`E3`, commit `10e9152`).
- **Pendiente externo al cierre de E2:**
  - Publicación de `ag15/diego-reglas-bitacora` (`E4` y `E5`) para alinear el nombre literal de la regla preventiva en `AGENTS.md` e integrar las cuatro ramas en el PR único del equipo.
