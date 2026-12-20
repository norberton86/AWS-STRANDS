"""Streaming SSE del agente: serialización de eventos y transmisión de resultados."""

import json
from typing import Any, AsyncIterator

from strands import Agent

from esquemas import Entrada, ResumenCarrito


# Serializa un dict a un evento SSE (JSON con tildes y cierre \n\n).
def sse(evento: dict) -> str:
    return f"data: {json.dumps(evento, ensure_ascii=False, default=str)}\n\n"


async def transmitir(agente: Agent, entrada: Entrada) -> AsyncIterator[str]:
    # Reanudar = enviar las respuestas a las interrupciones; si no, un prompt nuevo
    if entrada.interrupt_responses:
        prompt: Any = [
            {
                "interruptResponse": {
                    "interruptId": r.interrupt_id,
                    "response": r.response,
                }
            }
            for r in entrada.interrupt_responses
        ]
    else:
        prompt = entrada.prompt

    try:
        async for evento in agente.stream_async(
            prompt, structured_output_model=ResumenCarrito
        ):
            # Solo el evento final trae "result" (AgentResult). Los demás eventos
            # intermedios no lo traen; se ignoran porque necesitamos el resultado
            # para saber si el agente se interrumpió o terminó antes de responder
            # al cliente.
            # Para reenviar también los eventos intermedios, descomentar:
            # if "data" in evento:
            #     # Fragmento de texto generado por el modelo
            #    yield sse({"type": "text", "data": evento["data"]})
            #     continue
            # if "current_tool_use" in evento:
            #     # Herramienta que el agente está invocando (se emite varias veces)
            #     herramienta = evento["current_tool_use"]
            #     yield sse({"type": "tool", "name": herramienta.get("name")})
            #     continue
            # if "reasoning" in evento and "reasoningText" in evento:
            #     # Razonamiento del modelo, si el proveedor lo emite
            #     yield sse({"type": "reasoning", "data": evento["reasoningText"]})
            #     continue
            resultado = evento.get("result")
            if resultado is None:
                continue

            if resultado.stop_reason == "interrupt":
                # El cliente debe aprobar / aportar información y volver a invocar
                yield sse(
                    {
                        "type": "interrupt",
                        "interrupts": [
                            {"id": i.id, "name": i.name, "reason": i.reason}
                            for i in resultado.interrupts
                        ],
                    }
                )
            else:
                salida = resultado.structured_output
                yield sse(
                    {
                        "type": "result",
                        "output": salida.model_dump() if salida else None,
                    }
                )
    except Exception as e:
        yield sse({"type": "error", "error": str(e)})
