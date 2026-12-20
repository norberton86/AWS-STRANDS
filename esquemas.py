"""Esquemas Pydantic compartidos por los capítulos 3 a 6.

- Salida estructurada del agente (Formatted Output): ResumenCarrito.
- Contrato de la API del capítulo 6: Entrada y RespuestaInterrupcion.
"""

from typing import Any

from pydantic import BaseModel, Field


# Capítulos 3 a 6. Sin interrupciones (capítulo 3) el pedido termina 'listo';
# con la interrupción de confirmación (capítulos 4 a 6) depende de la respuesta del usuario.
class ResumenCarrito(BaseModel):
    cliente: str = Field(description="Nombre del cliente")
    cantidad_items: int = Field(description="Número total de artículos en el carrito")
    descuento_aplicado: bool = Field(
        description="Indica si se aplicó el descuento por superar los 50 euros"
    )
    total: float = Field(description="Importe total final en euros")
    estado: str = Field(
        description=(
            "Estado del pedido: 'listo' si no requiere confirmación, 'confirmado' o "
            "'cancelado' según la respuesta del usuario, o 'vacio' si no hay productos"
        )
    )


# Capítulo 6: contrato de /invocations
class RespuestaInterrupcion(BaseModel):
    interrupt_id: str = Field(description="Id de la interrupción a responder")
    response: Any = Field(description="Respuesta del usuario (p. ej. 's' o 'n')")


class Entrada(BaseModel):
    prompt: str = Field(default="", description="Mensaje del usuario")
    interrupt_responses: list[RespuestaInterrupcion] = Field(
        default_factory=list, description="Respuestas a interrupciones pendientes"
    )
