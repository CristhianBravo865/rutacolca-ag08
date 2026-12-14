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
