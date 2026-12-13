"""HU-RC-21 · Cálculo del reembolso por cancelación (ver specs/hu-rc-21/spec.md)."""
from decimal import ROUND_HALF_UP, Decimal

from rutacolca import politica

CENTIMOS = Decimal("0.01")

HORAS_REEMBOLSO_TOTAL = 72
HORAS_REEMBOLSO_MEDIO = 24


def _porcentaje(horas_antes, motivo):
    if motivo != "cliente":
        return 100
    if horas_antes >= HORAS_REEMBOLSO_TOTAL:
        return 100
    if horas_antes >= HORAS_REEMBOLSO_MEDIO:
        return 50
    return 0


def calcular_reembolso(monto_pagado, horas_antes, motivo):
    porcentaje = _porcentaje(horas_antes, motivo)
    monto = (Decimal(str(monto_pagado)) * porcentaje / 100).quantize(CENTIMOS, rounding=ROUND_HALF_UP)
    return {"monto": monto, "porcentaje": porcentaje, "requiere_supervisor": monto > politica.LIMITE_AGENTE}
