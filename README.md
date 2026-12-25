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
| 7 | `capitulo7.py` | [Evals: evaluar las respuestas y el uso de herramientas del agente](#capítulo-7-evals) |
| 8 | `capitulo8.py` | [Orquestación: Agent as a Tool](#capítulo-8-orquestación-con-agent-as-a-tool) |
| 9 | `capitulo9.py` | [Orquestación secuencial con Graph](#capítulo-9-orquestación-secuencial-con-graph) |
| 10 | `capitulo10.py` | [Orquestación en paralelo con Graph](#capítulo-10-orquestación-en-paralelo-con-graph) |
| 11 | `capitulo11.py` | [Orquestación colaborativa con Swarm](#capítulo-11-orquestación-colaborativa-con-swarm) |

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

Capítulos 1 a 5 y 7 a 11:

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

### Capítulo 7: Evals

Evalúa el asistente de compras con Strands Evals antes de publicarlo. El experimento crea un agente nuevo para cada caso y compara qué responde y qué herramientas llama cuando el carrito supera los 50 € (aplica un 10 % de descuento) y cuando queda por debajo (no aplica descuento).

`ToolCalled` verifica sin usar un LLM que el agente llamó a `agregar_producto`. Dos evaluadores usan un LLM como juez: `OutputEvaluator` comprueba el total y el descuento en la respuesta, y `TrajectoryEvaluator` compara las llamadas a herramientas con la secuencia esperada.

```powershell
python capitulo7.py
```

El script muestra las puntuaciones y sus motivos. También genera `evaluacion_carrito.json` con la definición del experimento e `informe_carrito.json` con los resultados.

### Capítulo 8: Orquestación con Agent as a Tool

El asistente comercial cotiza dos unidades de `PRO-10` con IVA. El agente orquestador conserva el control del flujo principal: llama al especialista de precios, calcula el subtotal y se lo pasa al especialista de impuestos. Con ambos resultados, responde al cliente con el subtotal, el IVA y el total.

Los especialistas se exponen como herramientas con `@tool` (`consultar_precios` y `consultar_impuestos`). Devuelven JSON validado por Pydantic mediante `structured_output_model`, con los esquemas `Precio` e `Impuesto` definidos en `esquema_orchestation.py`.

```powershell
python capitulo8.py
```

El script imprime las llamadas a especialistas en el orden en que aparecen en los mensajes del orquestador y luego muestra la respuesta final.

### Capítulo 9: Orquestación secuencial con Graph

El asistente comercial cotiza dos unidades de `PRO-10` con IVA. Con `GraphBuilder`, las aristas fijan el orden del flujo: **`precios` → `impuestos` → `cotizacion`**. A diferencia del capítulo 8, no hay un agente que decida a quién llamar: el grafo ejecuta cada etapa cuando termina su predecesora.

`precios` consulta el precio unitario y calcula el subtotal. `impuestos` usa ese subtotal para calcular el IVA y pasa ambos importes a `cotizacion`, que redacta la respuesta final. Los dos primeros nodos generan JSON validado por Pydantic mediante `structured_output_model`, con los esquemas `Subtotal` e `Impuesto`.

```powershell
python capitulo9.py
```

El script imprime el recorrido real del grafo (`execution_order`), las salidas estructuradas intermedias y la cotización final.

### Capítulo 10: Orquestación en paralelo con Graph

El asistente comercial consulta el precio y la disponibilidad de `PRO-10`. Con `GraphBuilder`, los nodos `precios` y `stock` se ejecutan en paralelo porque no dependen entre sí. Las dos aristas hacia `resumen` hacen que ese nodo solo empiece cuando ambos hayan terminado, sin importar en qué orden.

`precios` y `stock` devuelven JSON validado por Pydantic mediante `structured_output_model`, con los esquemas `Precio` y `Stock`. El nodo `resumen` combina los dos resultados en una sola respuesta.

```powershell
python capitulo10.py
```

El script imprime el orden de finalización (`execution_order`), las salidas estructuradas, el resumen y el tiempo total de ejecución en milisegundos.

### Capítulo 11: Orquestación colaborativa con Swarm

El asistente comercial atiende dos consultas sobre `PRO-10`. Con `Swarm`, los agentes `ventas` y `facturacion` se pasan el control entre sí sin un flujo fijo: cada uno decide si responde o si cede la tarea. Si el cliente solo pide el precio unitario, responde `ventas`. Si pide el total con IVA, `ventas` calcula el subtotal, se lo cede a `facturacion` junto con el `monto`, y `facturacion` aplica el IVA.

`facturacion` devuelve JSON validado por Pydantic mediante `structured_output_model`, con el esquema `Factura`. El Swarm limita la ejecución con `max_handoffs`, `max_iterations` y `execution_timeout`, para cortar bucles de handoffs o modelos que se cuelguen.

```powershell
python capitulo11.py
```

El script imprime el recorrido de agentes (`node_history`) y la respuesta final de cada consulta.

## Documentación

- [Strands Agents](https://strandsagents.com/docs/)
- [Amazon Bedrock AgentCore Runtime: contrato HTTP](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/runtime-http-protocol-contract.html)
