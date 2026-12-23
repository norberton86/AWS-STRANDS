"""Tools mínimas compartidas por los capítulos de orquestación (8 a 11)."""

from strands import tool

CATALOGO = {
    "PRO-10": {"precio": 25.0, "stock": 40},
    "PRO-20": {"precio": 60.0, "stock": 0},
}


@tool
def obtener_precio(codigo: str) -> float:
    """Devuelve el precio unitario en euros de un producto del catálogo.

    Args:
        codigo: Código del producto (p. ej. "PRO-10").
    """
    return CATALOGO[codigo.upper()]["precio"]


@tool
def obtener_stock(codigo: str) -> int:
    """Devuelve las unidades disponibles en inventario de un producto.

    Args:
        codigo: Código del producto (p. ej. "PRO-10").
    """
    return CATALOGO[codigo.upper()]["stock"]


@tool
def calcular_iva(monto: float, tasa: float = 0.21) -> float:
    """Calcula el IVA de un monto.

    Args:
        monto: Base sobre la que se calcula el impuesto.
        tasa: Tasa como fracción (0.21 equivale al 21%).
    """
    if tasa > 1:
        tasa = tasa / 100
    return round(monto * tasa, 2)
