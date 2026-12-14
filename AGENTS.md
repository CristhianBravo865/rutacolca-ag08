# AG-15 · RutaColca

Plataforma de reservas de tours al valle del Colca. Python 3.12 en CI, paquete `rutacolca/`.

## Cómo trabajar

1. Lee `specs/hu-rc-21/spec.md`, la política en `rutacolca/politica.py` y los casos de `tests/test_reembolso.py`. Si falta alguno, consulta la rama del equipo que lo contiene antes de implementar.
2. Por cada tarea, identifica el criterio y ejecuta la prueba que lo expresa. Si falta, añade una prueba aparte. Comprueba que falla por la causa prevista (rojo), implementa el cambio mínimo (verde) y refactoriza con las pruebas en verde.
3. Registra en la bitácora el prompt, la propuesta, las correcciones, los tiempos y los resultados. Presenta el diff y las pruebas a una persona para que revise alcance, seguridad y bordes antes de aprobar. Haz un commit por tarea con `HU-RC-21` en el mensaje.

## Compuertas obligatorias

Desde la raíz del conjunto integrado, ejecuta ambos comandos antes de proponer la entrega.

```sh
python -m pytest -q tests
python calidad/verificar.py rutacolca.reembolso
```

Exige 15/15 pruebas de aceptación y 7/7 compuertas con salida 0. Si falla alguna, registra el fallo, corrige la causa y repite ambas comprobaciones. Conserva los umbrales del verificador.

## Prohibido

- **Dinero.** Evita `float` y `round`. Usa `Decimal` desde texto y cuantiza el resultado final a `Decimal("0.01")` con `ROUND_HALF_UP`. La mitad de S/ 120.25 debe dar S/ 60.13.
- **Política compartida.** No dupliques motivos ni límites. Valida con `politica.MOTIVOS` y deriva solo si el reembolso redondeado supera `politica.LIMITE_AGENTE`. Rechaza con `ValueError` montos fuera de (0, 10000], horas negativas y motivos desconocidos.
- **Dependencias.** Importa solo módulos internos, biblioteca estándar o paquetes de `calidad/dependencias_aprobadas.txt`. No instales paquetes sugeridos sin aprobación ni ocultes una importación fallida con un cálculo alternativo.
- **Alcance estricto y cálculo puro sin shell ni efectos secundarios.** Limita `calcular_reembolso(monto_pagado, horas_antes, motivo)` a devolver `monto`, `porcentaje` y `requiere_supervisor`. Prohibidos correo, red, subprocesos, escrituras y parámetros adicionales.
- **Pruebas.** Deriva los resultados de la especificación. Prohibido adaptar las expectativas al borrador o debilitar las pruebas entregadas. Comprueba 23, 24, 71 y 72 h (0, 50, 50 y 100 % para cliente), clima, operador, redondeo, igualdad y exceso del límite e inválidos.
- **Privacidad.** Usa solo datos ficticios en código, pruebas y prompts. Excluye credenciales y datos reales de clientes de los registros y del repositorio.
