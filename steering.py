"""Plugin de steering compartido por los capítulos 5 y 6.

La regla del descuento vive aquí, no en el system prompt: guía al agente justo cuando
es relevante (Context Engineering "just-in-time").
"""

from strands.vended_plugins.steering import Guide, Proceed, SteeringHandler

UMBRAL_DESCUENTO = 50.0
PORCENTAJE_DESCUENTO = 10

class SteeringDescuento(SteeringHandler):
    name = "steering-descuento"

    # Antes de ejecutar un tool: solo interviene cuando el tool es `aplicar_descuento`
    # y valida que el descuento sea legítimo; el resto de tools pasa sin revisión
    async def steer_before_tool(self, *, agent, tool_use, **kwargs):
        if tool_use["name"] != "aplicar_descuento":
            return Proceed(reason="El tool no requiere steering")

        # A partir de aquí el tool es `aplicar_descuento`
        if agent.state.get("descuento_aplicado"):
            return Guide(reason="El descuento ya fue aplicado; no lo repitas.")
 
        total = float(agent.state.get("total") or 0.0)

        if total <= UMBRAL_DESCUENTO:
            return Guide(
                reason=(
                    f"El total ({total}) no supera {UMBRAL_DESCUENTO} euros, "
                    "así que no corresponde descuento. Continúa sin aplicarlo."
                )
            )
        return Proceed(reason="El total supera el umbral; descuento permitido")

    # Después de cada respuesta del modelo: si olvidó el descuento, lo corrige
    async def steer_after_model(self, *, agent, message, stop_reason, **kwargs):
        herramientas = {
            bloque["toolUse"]["name"]
            for bloque in message.get("content", [])
            if "toolUse" in bloque
        }
        total = float(agent.state.get("total") or 0.0)
        pendiente = (
            total > UMBRAL_DESCUENTO and not agent.state.get("descuento_aplicado")
        )
        # Solo interviene cuando el modelo intenta cerrar (sin más productos/descuento)
        if pendiente and not herramientas & {"agregar_producto", "aplicar_descuento"}:
            return Guide(
                reason=(
                    f"El total ({total}) supera {UMBRAL_DESCUENTO} euros y aún no se "
                    f"aplicó descuento. Llama a `aplicar_descuento(porcentaje="
                    f"{PORCENTAJE_DESCUENTO})` antes de responder."
                )
            )
        return Proceed(reason="Nada que corregir")
