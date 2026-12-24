"""Capítulo 10: Orquestación en paralelo.

Un Graph donde `precios` y `stock` no dependen entre sí, así que se ejecutan a la vez.
`resumen` espera a que ambos terminen y combina sus resultados.

    precios ──┐
              ├──► resumen
    stock  ───┘

Cada agente declara `structured_output_model`: su salida es un JSON validado por
Pydantic y el prompt de `resumen` explica qué significa cada campo que recibe.

Docs: https://strandsagents.com/docs/user-guide/concepts/multi-agent/graph/
"""

from strands import Agent
from strands.multiagent import GraphBuilder

from esquema_orchestation import Precio, Stock
from model_factory import ModelFactory
from tool_orchestation import obtener_precio, obtener_stock

modelo = ModelFactory.create()


def crear_agente(nombre, prompt, tools=None, salida=None) -> Agent:
    return Agent(
        name=nombre,
        model=modelo,
        system_prompt=prompt,
        tools=tools or [],
        structured_output_model=salida,
        callback_handler=None,
    )


precios = crear_agente(
    "precios", "Indica el precio unitario del producto con la tool.", [obtener_precio], Precio
)
stock = crear_agente(
    "stock", "Indica las unidades disponibles del producto con la tool.", [obtener_stock], Stock
)
resumen = crear_agente(
    "resumen",
    "Recibirás dos JSON: uno del agente de precios (`precio_unitario`) y otro del "
    "agente de stock (`unidades`). Resume en una frase el precio y el stock.",
)

builder = GraphBuilder()
builder.add_node(precios, "precios")
builder.add_node(stock, "stock")
builder.add_node(resumen, "resumen")
builder.add_edge("precios", "resumen")
builder.add_edge("stock", "resumen")
builder.set_execution_timeout(300) # 5 minutos
grafo = builder.build()

resultado = grafo("Producto PRO-10.")
print(
    "Recorrido (orden de finalización):",
    ", ".join(nodo.node_id for nodo in resultado.execution_order),
)
print(resultado.results["precios"].result.structured_output)
print(resultado.results["stock"].result.structured_output)
print(resultado.results["resumen"].result)
print(f"Tiempo total: {resultado.execution_time} ms")
