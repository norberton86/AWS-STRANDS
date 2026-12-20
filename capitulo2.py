"""Capítulo 2: Context Management (strategy API).

Mismo ejemplo (un asistente de ventas con una conversación larga) ejecutado tres
veces con el parámetro `context_manager` del Agent, la API vigente del SDK
(los `conversation_manager` están deprecados y se eliminan en v2.0.0):

1. Drop:      Offload.drop("*")      -> descarta los mensajes más antiguos (equivale a una ventana deslizante).
2. Summarize: Offload.summarize("*") -> resume los mensajes antiguos en lugar de perderlos.
3. Auto:      context_manager="auto" -> pipeline con valores por defecto del SDK.

Cada estrategia se dispara según `context_utilization` (uso de la ventana de contexto) y
protege los últimos mensajes con `preserve_recent`.

Docs: https://strandsagents.com/docs/user-guide/sdk/context-management/
"""

import logging

from strands import Agent
from strands.context_manager import Offload

from model_factory import ModelFactory

# Qwen devuelve su razonamiento como bloques `reasoningContent`, que Ollama no admite
# al reenviar el historial. Strands los omite y avisa en cada llamada; es inofensivo,
# así que se silencia solo ese logger para no ensuciar la salida de la demo.
logging.getLogger("strands.models.ollama").setLevel(logging.ERROR)

SYSTEM_PROMPT = "Eres un asistente de ventas. Responde en español, en una sola frase corta."

# Porcentaje de la ventana de contexto. Es deliberadamente bajo (0.5% de la ventana por
# defecto de 200 000 tokens = 1000 tokens) para que la demo dispare las estrategias pronto;
# en producción se usa algo como "80%"
UMBRAL_DEMO = "0.5%"

# Misma conversación para las tres variantes. El dato clave va en el segundo turno porque
# el SDK siempre conserva el primer mensaje del usuario
RELLENO = (
    " Necesito que quede anotado con todo detalle en el pedido: envío urgente a domicilio,"
    " embalaje reforzado antiguo y resistente, factura a nombre de la empresa, y que el"
    " producto llegue con su caja original, manual en castellano y garantía de dos años."
)
CONVERSACION = [
    "Hola, quiero hacer un pedido.",
    "Soy Laura y quiero comprar un teclado de 45 euros." + RELLENO,
    "También un ratón de 25 euros." + RELLENO,
    "Añade un monitor de 180 euros." + RELLENO,
    "Y una webcam de 60 euros." + RELLENO,
    "Incluye unos auriculares de 80 euros." + RELLENO,
    "Por último, una alfombrilla de 10 euros." + RELLENO,
]
PREGUNTA_FINAL = "¿Cómo me llamo y cuál fue el primer producto que pedí?"




def main() -> None:
    # # 1. Drop: al superar el umbral elimina los mensajes antiguos y conserva los 4 últimos
    # print("\n=== 1. Drop (ventana deslizante) ===")
    # agente_drop = Agent(
    #     model=ModelFactory.create(),
    #     system_prompt=SYSTEM_PROMPT,
    #     callback_handler=None,
    #     context_manager={
    #         "strategies": [
    #             Offload.drop("*").when(context_utilization=UMBRAL_DEMO, preserve_recent=4)
    #         ]
    #     },
    # )
    # for i, turno in enumerate(CONVERSACION, start=1):
    #     agente_drop(turno)
    #     print(f"Turno {i}: {len(agente_drop.messages)} mensajes en el historial")
    # respuesta = agente_drop(PREGUNTA_FINAL)
    # print(f"Pregunta final: {PREGUNTA_FINAL}")
    # print(f"Respuesta: {respuesta}")
    # print(f"Mensajes finales: {len(agente_drop.messages)}")

    # 2. Summarize: al superar el umbral resume lo antiguo con el propio modelo del agente
    # print("\n=== 2. Summarize ===")
    # agente_summarize = Agent(
    #     model=ModelFactory.create(),
    #     system_prompt=SYSTEM_PROMPT,
    #     callback_handler=None,
    #     context_manager={
    #         "strategies": [
    #             Offload.summarize("*").when(context_utilization=UMBRAL_DEMO, preserve_recent=4)
    #         ]
    #     },
    # )
    # for i, turno in enumerate(CONVERSACION, start=1):
    #     agente_summarize(turno)
    #     print(f"Turno {i}: {len(agente_summarize.messages)} mensajes en el historial")
    # respuesta = agente_summarize(PREGUNTA_FINAL)
    # print(f"Pregunta final: {PREGUNTA_FINAL}")
    # print(f"Respuesta: {respuesta}")
    # print(f"Mensajes finales: {len(agente_summarize.messages)}")

    # # 3. Auto: trunca resultados grandes de tools y resume al 85% de la ventana
    print('\n=== 3. Auto (context_manager="auto") ===')
    agente_auto = Agent(
        model=ModelFactory.create(),
        system_prompt=SYSTEM_PROMPT,
        callback_handler=None,
        context_manager="auto",
    )
    for i, turno in enumerate(CONVERSACION, start=1):
        agente_auto(turno)
        print(f"Turno {i}: {len(agente_auto.messages)} mensajes en el historial")
    respuesta = agente_auto(PREGUNTA_FINAL)
    print(f"Pregunta final: {PREGUNTA_FINAL}")
    print(f"Respuesta: {respuesta}")
    print(f"Mensajes finales: {len(agente_auto.messages)}")


if __name__ == "__main__":
    main()
