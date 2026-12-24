"""Capítulo 9: Orquestación secuencial.

Un Graph con aristas encadenadas: cada agente se ejecuta cuando termina el anterior y
recibe su salida como entrada.

    precios ──► impuestos ──► cotizacion

Para que los agentes compartan información con un formato estándar, cada uno declara
`structured_output_model`: su salida es un JSON validado por Pydantic. El agente
siguiente recibe ese JSON y su prompt explica qué significa cada campo.

Docs: https://strandsagents.com/docs/user-guide/concepts/multi-agent/graph/
"""

from strands import Agent
from strands.multiagent import GraphBuilder

from esquema_orchestation import Impuesto, Subtotal
from model_factory import ModelFactory
from tool_orchestation import calcular_iva, obtener_precio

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
    "precios",
    "Busca el precio unitario con la tool y calcula el subtotal.",
    [obtener_precio],
    Subtotal,
)
impuestos = crear_agente(
    "impuestos",
    "Recibirás el JSON del agente de precios: `subtotal` es la base imponible. "
    "Calcula su IVA con la tool y devuelve ese subtotal en `monto`.",
    [calcular_iva],
    Impuesto,
)
cotizacion = crear_agente(
    "cotizacion",
    "Recibirás el JSON del agente de impuestos: `monto` es el subtotal e `iva` su IVA. "
    "Redacta una cotización de una línea con subtotal, IVA y total (monto + iva).",
)

builder = GraphBuilder()
builder.add_node(precios, "precios")
builder.add_node(impuestos, "impuestos")
builder.add_node(cotizacion, "cotizacion")
builder.add_edge("precios", "impuestos")
builder.add_edge("impuestos", "cotizacion")
# Opcional: el grafo detecta que "precios" no tiene dependencias.
# builder.set_entry_point("precios")
builder.set_execution_timeout(300) # 5 minutos
grafo = builder.build()

resultado = grafo("Cotiza 2 unidades de PRO-10.")
print("Recorrido:", " -> ".join(nodo.node_id for nodo in resultado.execution_order))
print(resultado.results["precios"].result.structured_output)
print(resultado.results["impuestos"].result.structured_output)
print(resultado.results["cotizacion"].result)
