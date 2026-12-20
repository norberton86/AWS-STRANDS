"""Tools compartidas por los capítulos 3 a 6 (carrito de compra).

Leen y escriben en agent.state a través de ToolContext. `confirmar_compra` emite una
interrupción (capítulos 4 a 6); el capítulo 3 solo usa las dos primeras.
"""

from strands import ToolContext, tool


@tool(context=True)
def agregar_producto(nombre: str, precio: float, tool_context: ToolContext) -> dict:
    """Agrega un producto al carrito de compra y recalcula el total acumulado.

    Úsala una vez por cada artículo que el cliente quiera comprar. El carrito y el
    total se guardan en agent.state, así que persisten entre llamadas.

    Args:
        nombre: Nombre del producto tal como lo dijo el cliente (p. ej. "teclado").
        precio: Precio unitario del producto en euros (p. ej. 45.0).

    Returns:
        Un diccionario con `items` (cantidad de artículos en el carrito) y `total`
        (suma de precios del carrito en euros, redondeada a 2 decimales).
    """
    carrito = list(tool_context.agent.state.get("carrito") or [])
    carrito.append({"nombre": nombre, "precio": precio})
    tool_context.agent.state.set("carrito", carrito)

    total = round(sum(item["precio"] for item in carrito), 2)
    tool_context.agent.state.set("total", total)
    return {"items": len(carrito), "total": total}


@tool(context=True)
def aplicar_descuento(porcentaje: float, tool_context: ToolContext) -> dict:
    """Aplica un descuento porcentual sobre el total actual del carrito.

    Úsala solo cuando el total acumulado supere los 50 euros y después de haber
    agregado todos los productos. El descuento se aplica una única vez: si ya se
    aplicó, no vuelve a modificar el total.

    Args:
        porcentaje: Porcentaje de descuento expresado de 0 a 100 (p. ej. 10 para un 10%,
            no 0.10).

    Returns:
        Un diccionario con `total` (importe tras el descuento, en euros, redondeado a
        2 decimales) y `descuento_aplicado` (siempre True).
    """
    total_actual = float(tool_context.agent.state.get("total") or 0.0)
    descuento_aplicado = bool(tool_context.agent.state.get("descuento_aplicado") or False)

    if descuento_aplicado:
        return {"total": total_actual, "descuento_aplicado": True}

    nuevo_total = round(total_actual * (1 - porcentaje / 100), 2)
    tool_context.agent.state.set("total", nuevo_total)
    tool_context.agent.state.set("descuento_aplicado", True)
    return {"total": nuevo_total, "descuento_aplicado": True}


@tool(context=True)
def confirmar_compra(tool_context: ToolContext) -> dict:
    """Pide al usuario la confirmación final antes de cerrar la compra.

    Úsala como último paso, cuando el carrito esté completo y el descuento ya se haya
    evaluado. Pausa la ejecución con una interrupción (`aprobacion-compra`) que muestra
    los artículos y el total, y continúa cuando el usuario responde. Solo "s", "si",
    "sí", "y" o "yes" se consideran una aprobación.

    Returns:
        Un diccionario con `confirmada` (True si el usuario aprobó, False si no) y
        `total` (importe final del carrito en euros).
    """
    total = float(tool_context.agent.state.get("total") or 0.0)
    carrito = tool_context.agent.state.get("carrito") or []

    # Pausa la ejecución del agente. Al reanudar, devuelve la respuesta humana.
    respuesta = tool_context.interrupt(
        "aprobacion-compra",
        reason={"mensaje": "¿Confirmas la compra?", "items": carrito, "total": total},
    )

    if str(respuesta).strip().lower() not in ("s", "si", "sí", "y", "yes"):
        tool_context.agent.state.set("confirmada", False)
        return {"confirmada": False, "total": total}

    tool_context.agent.state.set("confirmada", True)
    return {"confirmada": True, "total": total}
