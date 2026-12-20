"""Capítulo 3: Estado, salida estructurada y herramientas con ToolContext.

Un carrito de compra gestionado por el agente:

1. agent.state: las tools leen y escriben el carrito y el total mediante ToolContext.
2. Structured output: el resultado final se devuelve como un modelo Pydantic (ResumenCarrito).
3. Tool de descuento: aplica un porcentaje sobre el total guardado en el estado.

Docs: https://strandsagents.com/docs/user-guide/concepts/agents/state/
"""

from strands import Agent

from esquemas import ResumenCarrito
from model_factory import ModelFactory
from tools import agregar_producto, aplicar_descuento


# 1. Agente con regla de negocio y estado inicial (esquema en esquemas.py, tools en tools.py)
agente = Agent(
    model=ModelFactory.create(),  # Proveedor vía MODEL_PROVIDER
    system_prompt=(
        "Eres un asistente de compras. Sigue siempre este orden en una sola "
        "ejecución:\n"
        "1. Llama a `agregar_producto` por cada artículo indicado.\n"
        "2. Revisa el total acumulado: si supera los 50 euros, llama a "
        "`aplicar_descuento(porcentaje=10)`. Si es de 50 euros o menos, no "
        "apliques descuento.\n"
        "3. Responde siguiendo el formato estructurado solicitado."
    ),
    tools=[agregar_producto, aplicar_descuento],
    state={"carrito": [], "total": 0.0, "descuento_aplicado": False},
)

# 2. Una sola llamada que agrega productos, evalúa el descuento y devuelve structured_output
resultado = agente(
    "Soy Laura. Agrega un teclado de 45.0 euros y un ratón de 25.0 euros.",
    structured_output_model=ResumenCarrito,
)

print("Structured Output (dict):", resultado.structured_output.model_dump())
print("State interno (carrito):", agente.state.get("carrito"))
print("State interno (total):", agente.state.get("total"))
print("State interno (descuento_aplicado):", agente.state.get("descuento_aplicado"))
