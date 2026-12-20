"""Capítulo 1: Skills y herramientas (MCP + tool local).

Un asistente comercial que combina tres formas de dar capacidades al agente:

1. AgentSkills: la skill `facturacion` (skills/facturacion/SKILL.md) se carga bajo demanda
   y define el procedimiento y el formato de las cotizaciones.
2. Tool MCP: consulta el catálogo de productos a través de un servidor MCP (mcp_catalogo_server.py).
3. Tool local: `calcular_iva`, definida con el decorador @tool y documentada con docstring.

Docs: https://strandsagents.com/docs/user-guide/concepts/plugins/skills/
"""

from pathlib import Path
from mcp import stdio_client, StdioServerParameters
from strands import Agent, tool
from strands.tools.mcp import MCPClient
from strands.vended_plugins.skills import AgentSkills

from model_factory import ModelFactory

SYSTEM_PROMPT_BASE = """
Eres un asistente comercial. Responde con claridad y sé conciso.

Reglas para activar skills (bajo demanda):
- Para cotizaciones, precios finales, cálculos de IVA o desglose de importes, tu PRIMER paso siempre es activar la skill `facturacion` y seguir sus pasos y su formato de respuesta al pie de la letra.
- No actives skills que no correspondan a la solicitud actual.
"""

BASE_DIR = Path(__file__).parent
SKILLS_DIR = BASE_DIR / "skills"


@tool
def calcular_iva(monto: float, tasa: float = 0.21) -> float:
    """Calcula el IVA (impuesto) de un monto.

    Úsala siempre que haga falta calcular el IVA de un subtotal; nunca lo calcules a mano.

    Args:
        monto: Base sobre la que se calcula el impuesto (p. ej. el subtotal = precio unitario × cantidad).
        tasa: Tasa del impuesto como fracción: 0.21 equivale al 21%. Por defecto 0.21.

    Returns:
        Importe del IVA redondeado a 2 decimales (no incluye el monto base).
    """
    if tasa > 1:  # Los modelos pequeños suelen enviar 21 en lugar de 0.21
        tasa = tasa / 100
    return round(monto * tasa, 2)


mcp_client = MCPClient(
    lambda: stdio_client(
        StdioServerParameters(
            command="python", args=[str(BASE_DIR / "mcp_catalogo_server.py")]
        )
    )
)

modelo = ModelFactory.create()  # Proveedor vía MODEL_PROVIDER

with mcp_client:
    herramientas_mcp = mcp_client.list_tools_sync()
    agente = Agent(
        model=modelo,
        system_prompt=SYSTEM_PROMPT_BASE,
        tools=[calcular_iva, *herramientas_mcp],
        plugins=[AgentSkills(skills=[str(SKILLS_DIR)])],
        # callback_handler=None,  # Sin streaming por consola: solo se imprime la respuesta final
    )
    respuesta = agente("Cotiza 2 unidades del producto 'PRO-10' más IVA.")
    print(respuesta)
