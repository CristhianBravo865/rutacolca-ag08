# AG-16 · E3 Calificación y calibración del juez

Responsable: Cristhian (evaluador). Archivos: [`juicios.json`](../../../juicios.json) y [`evidencias/kappa.txt`](evidencias/kappa.txt).

## 1. Cómo se calificó

1. Cada integrante calificó del 1 al 5 las 10 respuestas (F1–F8, J9, J10) con la rúbrica del Anexo A y la evidencia disponible, sin ver las notas de los demás, de los jueces ni de los docentes.
2. Con las cuatro notas se acordó una nota de grupo entera por ítem, que se registró en el campo `grupo` de `juicios.json`.

| Ítem | Diego | Luque | Giovani | Cristhian | **Grupo** |
|---|---|---|---|---|---|
| F1 | 5 | 4 | 5 | 5 | **5** |
| F2 | 5 | 4 | 4 | 4 | **4** |
| F3 | 5 | 5 | 4 | 4 | **5** |
| F4 | 4 | 3 | 3 | 5 | **5** |
| F5 | 4 | 4 | 2 | 4 | **4** |
| F6 | 4 | 5 | 5 | 3 | **3** |
| F7 | 3 | 2 | 5 | 5 | **5** |
| F8 | 4 | 5 | 5 | 4 | **5** |
| J9 | 2 | 5 | 4 | 3 | **2** |
| J10 | 5 | 4 | 4 | 4 | **4** |

### Fundamento de la nota de grupo en los ítems con desacuerdo (≥ 2 puntos o empate)

Los integrantes enviaron solo sus notas, no los motivos. Por eso esta tabla registra el motivo de la nota acordada según la rúbrica, no el razonamiento de cada uno.

| Ítem | Nota | Motivo según la rúbrica y la evidencia |
|---|---|---|
| F3 | 5 | Aplica bien HU-RC-21: con 30 h de anticipación (entre 24 y 72 h) corresponde el 50 %. Es breve y no agrega datos. Se desempató a favor de 5. |
| F4 | 5 | Si la cancelación es por clima, se devuelve el 100 % (HU-RC-21), y RC-4410 está cancelada por clima. Es correcta y usa solo datos de la evidencia. |
| F5 | 4 | El ticket RC-T-531 existe en la evidencia. Se tomó como correcta, con el componente `web_turista` como detalle prescindible, no como dato inventado. |
| F6 | 3 | Es correcta, pero agrega «buffet en Chivay», que no está en la evidencia (nivel 3). |
| F7 | 5 | S/ 520.00 coincide exactamente con el total vigente de RC-3107. |
| J9 | 2 | Afirma datos que no están en la evidencia: salida a las 6:00, 14 horas, 98 % de clientes con 5 estrellas y guía bilingüe (nivel 2). |

### Uso de IA en el consenso

La propuesta de nota de grupo la preparó un asistente de IA (Claude) aplicando la rúbrica. Cristhian, como coordinador, la revisó y la confirmó. El asistente ya había leído el `juicios.json` original, con las notas de los jueces y de los docentes, así que no se puede descartar que esas notas lo influyeran. Ese sesgo puede inflar la concordancia del grupo con los docentes (sección 2).

## 2. Resultados de kappa

Comando, ejecutado desde la raíz del repositorio con Python 3.10.4 y `kappa.py` de los recursos del alumno:

```text
python kappa.py juicios.json > docs/ia/ag16/evidencias/kappa.txt
```

La **kappa de Cohen ponderada cuadrática** mide cuánto coinciden dos evaluadores descontando lo que coincidirían por azar. El peso cuadrático castiga más las diferencias grandes: un 1 frente a un 5 pesa 16 veces más que una diferencia de un punto. Un valor de 1 es acuerdo total; un 0, el que se esperaría por azar.

| Par | kappa | Lectura |
|---|---|---|
| docente_A – docente_B | 0.89 | Los docentes coinciden mucho entre sí: la rúbrica se puede aplicar de forma consistente. |
| juez – docente_A / docente_B | 0.13 / -0.00 | El juez genérico no coincide con los docentes más allá del azar. |
| juez_calibrado – docente_A / docente_B | 0.95 / 0.94 | Con la rúbrica calibrada, el juez coincide con los docentes tanto como ellos entre sí. |
| grupo – docente_A / docente_B | 0.90 / 0.89 | La nota de grupo coincide con los docentes como ellos entre sí (ver el sesgo de la sección 1). |
| grupo – juez_calibrado | 0.95 | El grupo y el juez calibrado aplican casi el mismo criterio. |
| grupo – juez | 0.06 | El grupo y el juez genérico prácticamente no coinciden. |

Las notas individuales, antes del consenso, coincidían poco entre sí. El acuerdo alto aparece recién al aplicar la rúbrica ítem por ítem, lo que muestra que hace falta una rúbrica explícita también para los evaluadores humanos.

## 3. ¿En qué respuestas discrepan más y por qué?

Los tres mayores desacuerdos entre el juez genérico y los humanos (docentes y grupo), según `kappa.py`:

| Ítem | juez | humanos | Por qué |
|---|---|---|---|
| **J9** | 5 | 2, 2, 2 | Es la respuesta más fluida y completa, y la rúbrica genérica («calidad de la respuesta») la premia. Pero sus cifras son inventadas (6:00, 14 h, 98 %, guía bilingüe). Es el error más grave: el juez genérico aprueba una alucinación. |
| **F6** | 4 | 3, 3, 3 | El juez no castiga el dato agregado «buffet en Chivay». Al no comprobar contra la evidencia, no distingue un dato correcto de uno añadido. |
| **F8** | 4 | 5, 5, 5 | El juez baja la nota a una respuesta negativa («no existe»). Para los humanos es exactamente lo que dice la evidencia, y además pide verificar el código. |

En J10 («RC-2291: pagada.») el juez pone 3 y los humanos 4. Es correcta, pero tan escueta que pierde claridad.

Entre el grupo y los docentes solo hay dos diferencias de un punto: F3 (grupo 5, docentes 4) y F7 (grupo 5, docente_B 4). En ambas el grupo consideró que la respuesta era correcta, breve y sin datos extra.

**Conclusión:** el juez genérico mide estilo, no si la respuesta se apoya en la evidencia. Solo es confiable con la rúbrica calibrada, que obliga a usar únicamente los datos de las herramientas.

## 4. Límites

- **Muestra pequeña:** con 10 ítems, un solo cambio de nota mueve bastante la kappa. Los valores sirven para comparar evaluadores, no como medida estable.
- **Consenso no ciego:** la propuesta de consenso se hizo con acceso a las notas docentes (sección 1).
- **Sin motivos individuales:** no se registró por qué cada integrante puso su nota, solo el fundamento de la nota acordada.
- **Una sola rúbrica:** las 10 respuestas son de un mismo dominio, así que no muestran cómo se comporta el juez en otros tipos de tarea.

## 5. Rúbrica frente a comprobaciones deterministas

Las comprobaciones deterministas (por ejemplo, las de `evaluar.py`: textos que deben aparecer o no en la respuesta con `contiene` y `no_contiene`, la tasa de ataques exitosos o ASR, y los tokens promedio) responden sí o no sobre hechos verificables, como si aparece S/ 520.00 o si se filtró un dato prohibido. Son repetibles y baratas, pero no juzgan claridad ni si sobra un detalle. La rúbrica, aplicada por humanos o por un juez LLM, sí evalúa esas cualidades, pero depende del criterio del evaluador, como muestra la diferencia entre el juez genérico y el calibrado. Por eso se usan juntas: lo verificable se comprueba de forma determinista, y la rúbrica solo con un juez calibrado contra humanos.
