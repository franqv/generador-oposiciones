from typing import List, Optional
from pydantic import BaseModel, Field

class ImageRequest(BaseModel):
    """Instrucción para generar una imagen."""
    prompt: str = Field(..., description="Descripción visual detallada para el generador de imágenes (Nano Banana).")
    location_ref: str = Field(..., description="Referencia breve de dónde va la imagen (ej: 'Fig 1.2').")

class TopicOutput(BaseModel):
    """Estructura completa de un tema desarrollado."""
    title: str = Field(..., description="Tema XX. Título del tema.")
    content_markdown: str = Field(..., description="Contenido teórico completo en Markdown con LaTeX.")
    image_requests: List[ImageRequest] = Field(description="Lista de imágenes necesarias detectadas en el texto.")
    key_concepts: List[str] = Field(description="Conceptos clave para el resumen posterior.")

class BlockSummaryOutput(BaseModel):
    """Estructura del resumen de bloque."""
    summary_markdown: str = Field(..., description="Resumen esquemático del bloque.")
    mind_map_prompt: str = Field(..., description="Prompt detallado para generar el Mapa Mental del bloque.")