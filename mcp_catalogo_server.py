from mcp.server.mcpserver import MCPServer

mcp = MCPServer("catalogo")

CATALOGO = {
    "PRO-10": {"nombre": "Producto Pro 10", "precio_unitario": 150.0, "stock": 42},
    "PRO-20": {"nombre": "Producto Pro 20", "precio_unitario": 280.0, "stock": 0},
    "BAS-01": {"nombre": "Producto Basico 01", "precio_unitario": 45.5, "stock": 130},
}


@mcp.tool()
def obtener_producto(sku: str) -> dict:
    """Devuelve la ficha de un producto (nombre, precio unitario, stock) por SKU."""
    producto = CATALOGO.get(sku.strip().upper())
    if producto is None:
        return {"error": f"SKU '{sku}' no encontrado"}
    return {"sku": sku.strip().upper(), **producto}


if __name__ == "__main__":
    mcp.run(transport="stdio")
