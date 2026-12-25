"""Capítulo 11: Orquestación con Swarm.

Un Swarm es un equipo de agentes que se pasan el control entre sí (handoff) sin un
flujo fijo: cada agente decide si responde o si transfiere la tarea a otro.

    Solo precio: ventas responde.
    Total con IVA: ventas ──handoff──► facturacion responde.

El handoff pasa un diccionario `context` con los datos de la cotización. A diferencia
de `structured_output_model`, ese diccionario no se valida con Pydantic.
"""

from strands import Agent
from strands.multiagent import Status, Swarm

from model_factory import ModelFactory
from esquema_orchestation import Factura
from tool_orchestation import calcular_iva, obtener_precio


def crear_swarm() -> Swarm:
    modelo = ModelFactory.create()

    ventas = Agent(
        name="ventas",
        model=modelo,
        system_prompt=(
            "Eres el agente de ventas. Consulta el precio unitario con obtener_precio. "
            "Si el cliente solo pide el precio unitario, responde en euros sin delegar. "
            "Si pide el total con IVA, calcula el subtotal (precio unitario por cantidad) "
            "y cede el control a facturacion indicándole el `monto` (subtotal sin IVA "
            "en euros, como número)."
        ),
        tools=[obtener_precio],
        callback_handler=None,
    )
    
    facturacion = Agent(
        name="facturacion",
        model=modelo,
        system_prompt=(
            "Eres el agente de facturación. Recibes de ventas el `monto`. "
            "Usa calcular_iva con ese `monto` y la tasa del 21 %."
        ),
        tools=[calcular_iva],
        structured_output_model=Factura,
        callback_handler=None,
    )

    return Swarm(
        [ventas, facturacion],
        entry_point=ventas,
        max_handoffs=3, 
        max_iterations=4, # máximo de ejecuciones de nodo
        execution_timeout=300, # 5 minutos
    )


if __name__ == "__main__":
    for consulta in (
        "¿Cuál es el precio unitario de PRO-10?",
        "¿Cuál es el total con IVA de 2 unidades de PRO-10?",
    ):
        print(f"\nCliente: {consulta}")
        resultado = crear_swarm()(consulta)
        if resultado.status != Status.COMPLETED:
            raise RuntimeError(f"El Swarm no completó la consulta: {resultado.status.value}")

        recorrido = [nodo.node_id for nodo in resultado.node_history]
        print("Recorrido:", " -> ".join(recorrido))
        ultimo = resultado.results[recorrido[-1]].result
        print(ultimo.structured_output or ultimo)
