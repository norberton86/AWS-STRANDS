# AWS Strands: asistente comercial paso a paso

Serie práctica en español para construir un asistente comercial con [Strands Agents](https://strandsagents.com/docs/), desde el primer agente hasta su despliegue como servicio y su evaluación. Cada capítulo parte del ejemplo del anterior.

## Capítulos

| # | Archivo | Tema |
|---|---------|------|
| 1 | `capitulo1.py` | Skills y herramientas: AgentSkills, tool MCP y tool local con `@tool` |
| 2 | `capitulo2.py` | Context Management: estrategias Drop, Summarize y Auto |
| 3 | `capitulo3.py` | Estado (`agent.state`), salida estructurada y `ToolContext` |
| 4 | `capitulo4.py` | Interrupciones (human-in-the-loop) |
| 5 | `capitulo5.py` | Context Engineering y plugins de steering |
| 6 | `capitulo6.py` | Sesiones, memoria y streaming: servicio FastAPI compatible con AgentCore Runtime |
| 7 | `capitulo7.py` | Evals: evaluadores deterministas y LLM como juez |
| 8 | `capitulo8.py` | Middleware: envolver las llamadas al modelo y a las tools (medición, caché) |

## Estructura

- `tools.py`: herramientas del carrito (`agregar_producto`, `aplicar_descuento`, `confirmar_compra`).
- `steering.py`: plugin `SteeringDescuento`.
- `streaming.py`: serialización SSE y transmisión de eventos del agente.
- `esquemas.py`: modelos Pydantic (`Entrada`, `RespuestaInterrupcion`, `ResumenCarrito`).
- `model_factory.py`: selección del proveedor de modelo.
- `mcp_catalogo_server.py`: servidor MCP con el catálogo de productos.
- `skills/facturacion/`: skill de facturación.
- `body1.json`, `body2.json`: cuerpos de ejemplo para el capítulo 6.

## Instalación

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Proveedor de modelo

Se elige con la variable `MODEL_PROVIDER` (por defecto `ollama`). Valores: `ollama`, `ollama-cloud`, `gemini`, `openai`, `anthropic`, `bedrock`.

| Proveedor | Variables |
|-----------|-----------|
| `ollama` | `OLLAMA_HOST`, `OLLAMA_MODEL` |
| `ollama-cloud` | `OLLAMA_API_KEY`, `OLLAMA_CLOUD_MODEL` |
| `gemini` | `GEMINI_API_KEY`, `GEMINI_MODEL` |
| `openai` | `OPENAI_API_KEY`, `OPENAI_MODEL` |
| `anthropic` | `ANTHROPIC_API_KEY`, `ANTHROPIC_MODEL` |
| `bedrock` | `BEDROCK_MODEL_ID`, `AWS_REGION` |

## Ejecución

Capítulos 1 a 5, 7 y 8:

```powershell
python capituloN.py
```

### Capítulo 6: servicio web

```powershell
python capitulo6.py
```

El servicio escucha en el puerto 8080 (configurable con `PORT`) y expone `/ping` y `/invocations`. El header `X-Amzn-Bedrock-AgentCore-Runtime-Session-Id` es obligatorio: identifica la sesión y debe ser el mismo en todas las peticiones de una conversación. AgentCore exige al menos 33 caracteres.

1. Interacción inicial:

```powershell
curl.exe -N -X POST http://localhost:8080/invocations `
  -H "Content-Type: application/json" `
  -H "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id: demo-session-0000000000000000000001" `
  -d "@body1.json"
```

La respuesta es un evento `interrupt` con un `id` de interrupción.

2. Responder la interrupción (`"s"` aprueba, `"n"` rechaza). Pon el `id` recibido en `interrupt_id` de `body2.json` y envía:

```powershell
curl.exe -N -X POST http://localhost:8080/invocations `
  -H "Content-Type: application/json" `
  -H "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id: demo-session-0000000000000000000001" `
  -d "@body2.json"
```

Las sesiones se guardan en `./sessions/` (configurable con `SESSIONS_DIR`).

## Documentación

- [Strands Agents](https://strandsagents.com/docs/)
- [Amazon Bedrock AgentCore Runtime: contrato HTTP](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-http-protocol-contract.html)
