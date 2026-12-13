"""HU-RC-21 · Cálculo del reembolso por cancelación (ver specs/hu-rc-21/spec.md)."""
import math
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from rutacolca import politica

CENTIMOS = Decimal("0.01")
MONTO_MAXIMO = Decimal("10000")
HORAS_REEMBOLSO_TOTAL = 72
HORAS_REEMBOLSO_MEDIO = 24


def _monto_valido(monto_pagado):
    try:
        monto = Decimal(str(monto_pagado))
    except InvalidOperation as error:
        raise ValueError(f"monto no numérico: {monto_pagado!r}") from error
    if not monto.is_finite() or monto <= 0 or monto > MONTO_MAXIMO:
        raise ValueError(f"monto fuera de rango: {monto_pagado!r}")
    return monto


def _validar_horas_y_motivo(horas_antes, motivo):
    if isinstance(horas_antes, bool) or not isinstance(horas_antes, (int, float, Decimal)):
        raise ValueError(f"horas no numéricas: {horas_antes!r}")
    if not math.isfinite(horas_antes) or horas_antes < 0:
        raise ValueError(f"horas fuera de rango: {horas_antes!r}")
    if motivo not in politica.MOTIVOS:
        raise ValueError(f"motivo desconocido: {motivo!r}")


def _porcentaje(horas_antes, motivo):
    if motivo != "cliente":
        return 100
    if horas_antes >= HORAS_REEMBOLSO_TOTAL:
        return 100
    if horas_antes >= HORAS_REEMBOLSO_MEDIO:
        return 50
    return 0


def calcular_reembolso(monto_pagado, horas_antes, motivo):
    """Devuelve monto (Decimal, 2 decimales), porcentaje y si se deriva a un supervisor."""
    monto_pagado = _monto_valido(monto_pagado)
    _validar_horas_y_motivo(horas_antes, motivo)
    porcentaje = _porcentaje(horas_antes, motivo)
    monto = (monto_pagado * porcentaje / 100).quantize(CENTIMOS, rounding=ROUND_HALF_UP)
    return {"monto": monto, "porcentaje": porcentaje, "requiere_supervisor": monto > politica.LIMITE_AGENTE}
