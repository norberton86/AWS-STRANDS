"""Capítulo 8: Orquestación con "agent as a tool".

Un agente orquestador decide a qué agente especialista llamar. Cada especialista es un
Agent envuelto con @tool: para el orquestador es una herramienta más.

    orquestador ──► consultar_precios   (agente de precios)
                └─► consultar_impuestos (agente de impuestos)

Cada especialista declara `structured_output_model` y devuelve su resultado como JSON
validado por Pydantic; el prompt del orquestador explica cómo interpretarlo.

Docs: https://strandsagents.com/docs/user-guide/concepts/multi-agent/agents-as-tools/
"""

from strands import Agent, tool

from esquema_orchestation import Impuesto, Precio
from model_factory import ModelFactory
from tool_orchestation import calcular_iva, obtener_precio

modelo = ModelFactory.create()


@tool
def consultar_precios(consulta: str) -> str:
    """Consulta el precio unitario de un producto del catálogo.

    Args:
        consulta: Pregunta sobre el precio de un producto (p. ej. "precio de PRO-10").
    """
    agente = Agent(
        model=modelo,
        system_prompt="Eres el agente de precios. Usa la tool y responde solo con el dato.",
        tools=[obtener_precio],
        structured_output_model=Precio,
        callback_handler=None,
    )
    return str(agente(consulta))


@tool
def consultar_impuestos(consulta: str) -> str:
    """Calcula el IVA de un importe.

    Args:
        consulta: Petición de cálculo de IVA con el importe (p. ej. "IVA de 50 euros").
    """
    agente = Agent(
        model=modelo,
        system_prompt="Eres el agente de impuestos. Usa la tool y responde solo con el dato.",
        tools=[calcular_iva],
        structured_output_model=Impuesto,
        callback_handler=None,
    )
    return str(agente(consulta))


orquestador = Agent(
    model=modelo,
    system_prompt=(
        "Eres un asistente comercial. Delega: usa consultar_precios (devuelve JSON con "
        "`precio_unitario`) y consultar_impuestos (devuelve JSON con `monto` e `iva`) "
        "sobre el subtotal (precio_unitario × cantidad). Responde con una frase breve "
        "con subtotal, IVA y total (subtotal + iva)."
    ),
    tools=[consultar_precios, consultar_impuestos],
    callback_handler=None,
)

respuesta = orquestador("¿Cuánto cuestan 2 unidades de PRO-10 con IVA?")

llamadas = [
    bloque["toolUse"]["name"]
    for mensaje in orquestador.messages
    for bloque in mensaje["content"]
    if "toolUse" in bloque
]
print("Recorrido (llamadas del orquestador):", ", ".join(llamadas) or "ninguna")
print(respuesta)
