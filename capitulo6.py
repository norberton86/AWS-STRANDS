"""Capítulo 6: Session Management, memoria y streaming (despliegue como servicio).

El agente del capítulo 5 expuesto como servicio web con FastAPI:

1. Endpoints `/ping` y `/invocations`, el contrato de AgentCore Runtime y del despliegue en Docker (puerto 8080, configurable con PORT).
2. SnapshotSessionManager + LocalFileStorage: la sesión (mensajes, estado e interrupciones) persiste entre peticiones.
3. Streaming de eventos por SSE (Server-Sent Events).
4. Las interrupciones se responden enviando `interrupt_responses` con el mismo id de sesión (header obligatorio).

Uso: python capitulo6.py
Docs: https://strandsagents.com/docs/user-guide/deploy/
"""

import os

from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import StreamingResponse
from strands import Agent
from strands.session import SnapshotSessionManager
from strands.storage import LocalFileStorage

from esquemas import Entrada
from model_factory import ModelFactory
from steering import SteeringDescuento
from streaming import transmitir
from tools import agregar_producto, aplicar_descuento, confirmar_compra

DIRECTORIO_SESIONES = os.environ.get("SESSIONS_DIR", "./sessions/")
HEADER_SESION = "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id"


# 1. Session Management: el agente se reconstruye en cada petición y la sesión
#    restaura mensajes, agent.state e interrupciones pendientes.
def construir_agente(session_id: str) -> Agent:
    session_manager = SnapshotSessionManager(
        session_id=session_id,
        storage=LocalFileStorage(DIRECTORIO_SESIONES),
    )
    return Agent(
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
        session_manager=session_manager,
        # Solo se usa en una sesión nueva; si existe, se restaura el estado guardado
        state={
            "carrito": [],
            "total": 0.0,
            "descuento_aplicado": False,
            "confirmada": False,
        },
    )


# 2. API compatible con Amazon Bedrock AgentCore: /ping e /invocations (esquemas en esquemas.py)
app = FastAPI(title="Strands Agent Server", version="1.0.0")

@app.post("/invocations")
async def invocations(
    entrada: Entrada,
    session_id: str = Header(alias=HEADER_SESION, min_length=1),
):
    if not entrada.prompt and not entrada.interrupt_responses:
        raise HTTPException(
            status_code=400,
            detail="Envía 'prompt' o 'interrupt_responses'.",
        )

    try:
        agente = construir_agente(session_id)  # restaura la sesión si ya existe
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    # Responde en streaming con formato SSE a medida que llega cada evento.
    return StreamingResponse(
        transmitir(agente, entrada), media_type="text/event-stream"
    )


@app.get("/ping")
async def ping():
    return {"status": "Healthy"}


def main():
    import uvicorn

    # inicia el servidor con la aplicación FastAPI
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))


if __name__ == "__main__":
    main()
