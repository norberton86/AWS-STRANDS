"""Capítulo 4: Interrupciones (human-in-the-loop).

Igual que el capítulo 3, más un tool que pausa la ejecución para pedir confirmación humana:

1. `confirmar_compra` llama a tool_context.interrupt() antes de cerrar el pedido.
2. El agente se detiene con stop_reason == "interrupt" y devuelve la razón de la pausa.
3. El programa pregunta al usuario y reanuda el agente con `interruptResponse`.
4. El estado final del pedido queda como `confirmado`, `cancelado` o `vacio`.

Docs: https://strandsagents.com/docs/user-guide/concepts/interrupts/
"""

from strands import Agent

from esquemas import ResumenCarrito
from model_factory import ModelFactory
from tools import agregar_producto, aplicar_descuento, confirmar_compra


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
        "3. Llama a `confirmar_compra` para obtener la aprobación del usuario.\n"
        "4. Responde siguiendo el formato estructurado solicitado: estado "
        "'confirmado' si el usuario aprobó, 'cancelado' si no."
    ),
    tools=[agregar_producto, aplicar_descuento, confirmar_compra],
    state={
        "carrito": [],
        "total": 0.0,
        "descuento_aplicado": False,
        "confirmada": False,
    },
)

# 2. Ejecución: si el agente se interrumpe, pedimos la respuesta y reanudamos
prompt = "Soy Laura. Agrega un teclado de 45.0 euros y un ratón de 25.0 euros."
resultado = agente(prompt, structured_output_model=ResumenCarrito)

while resultado.stop_reason == "interrupt":
    respuestas = []
    for interrupcion in resultado.interrupts:
        print(f"\nInterrupción '{interrupcion.name}': {interrupcion.reason}")
        entrada = input("Tu respuesta (s/n): ")
        respuestas.append(
            {
                "interruptResponse": {
                    "interruptId": interrupcion.id,
                    "response": entrada,
                }
            }
        )
    resultado = agente(respuestas, structured_output_model=ResumenCarrito)

print("Structured Output (dict):", resultado.structured_output.model_dump())
print("State interno (carrito):", agente.state.get("carrito"))
print("State interno (total):", agente.state.get("total"))
print("State interno (descuento_aplicado):", agente.state.get("descuento_aplicado"))
print("State interno (confirmada):", agente.state.get("confirmada"))
