"""Capítulo 5: Context Engineering y Plugins/Hooks (steering).

Igual que el capítulo 4, pero la regla de negocio del descuento sale del system prompt
y pasa a un plugin de steering que guía la ejecución del agente:

1. `SteeringDescuento` (SteeringHandler) se registra con Agent(plugins=[...]).
2. steer_before_tool: revisa cada llamada a una tool y responde Guide (corregir) o Proceed (continuar).
3. steer_after_model: revisa la respuesta del modelo antes de aceptarla.
4. El resto del flujo (estado, salida estructurada e interrupciones) se mantiene.

Docs: https://strandsagents.com/docs/user-guide/concepts/plugins/steering/
"""

from strands import Agent

from esquemas import ResumenCarrito
from model_factory import ModelFactory
from steering import SteeringDescuento
from tools import agregar_producto, aplicar_descuento, confirmar_compra


# 1. Agente: el prompt es corto y genérico; el steering (steering.py) aporta las reglas de negocio
agente = Agent(
    model=ModelFactory.create(),  # Proveedor vía MODEL_PROVIDER
    system_prompt=(
        "Eres un asistente de compras. Llama a `agregar_producto` por cada "
        "artículo indicado, aplica descuentos cuando correspondan con "
        "`aplicar_descuento`, llama a `confirmar_compra` para obtener la "
        "aprobación del usuario y responde con el formato estructurado "
        "solicitado: estado 'confirmado' si el usuario aprobó, 'cancelado' si no."
    ),
    tools=[agregar_producto, aplicar_descuento, confirmar_compra],
    plugins=[SteeringDescuento()],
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
