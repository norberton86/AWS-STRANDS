"""Esquemas de salida estructurada compartidos por los capítulos de orquestación (8 a 10)."""

from pydantic import BaseModel, Field


class Precio(BaseModel):
    producto: str = Field(description="Código del producto")
    precio_unitario: float = Field(description="Precio por unidad, en euros")


class Stock(BaseModel):
    producto: str = Field(description="Código del producto")
    unidades: int = Field(description="Unidades disponibles en inventario")


class Subtotal(BaseModel):
    producto: str = Field(description="Código del producto")
    cantidad: int = Field(description="Unidades solicitadas")
    subtotal: float = Field(description="Precio unitario × cantidad, en euros")


class Impuesto(BaseModel):
    monto: float = Field(description="Base sobre la que se calculó el IVA, en euros")
    iva: float = Field(description="Importe del IVA, en euros")


class Factura(BaseModel):
    subtotal: float = Field(description="Importe sin IVA, en euros")
    iva: float = Field(description="Importe del IVA, en euros")
    total: float = Field(description="Subtotal más IVA, en euros")
