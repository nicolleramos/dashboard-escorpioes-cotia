"""Formatação de números no padrão brasileiro (1.234,5)."""
import math


def _nulo(x) -> bool:
    return x is None or (isinstance(x, float) and math.isnan(x))


def fmt_int(n) -> str:
    return "—" if _nulo(n) else f"{int(round(n)):,}".replace(",", ".")


def fmt_dec(x, casas: int = 2) -> str:
    if _nulo(x):
        return "—"
    return f"{x:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_pct(x, casas: int = 1) -> str:
    return "—" if _nulo(x) else fmt_dec(x, casas) + "%"
