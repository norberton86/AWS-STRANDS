---
name: facturacion
description: Genera cotizaciones con desglose de subtotal, IVA y total final. Úsala para cotizaciones, precios finales y cálculos de IVA.
---

# Facturación

Pasos para una cotización:

1. Obtén el precio unitario con la tool MCP `obtener_producto` (por SKU).
2. Si el stock es insuficiente, avísalo al usuario.
3. Calcula subtotal = precio unitario × cantidad.
4. Calcula el IVA con la tool `calcular_iva` (nunca a mano).
5. Responde con este desglose:

```
Producto: <nombre> (<sku>)
Cantidad: <n>
Subtotal: <subtotal>
IVA (<tasa>): <iva>
Total: <subtotal + iva>
```
