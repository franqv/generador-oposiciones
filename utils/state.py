from typing import TypedDict, List, Annotated, Optional
import operator
from .schemas import ImageRequest


class GraphState(TypedDict):
    # La cola de trabajo
    topics_queue: List[str]

    # DATOS DE CONTROL
    current_block: str
    current_topic_index: int  # Ej: 1
    original_topic: str  # NUEVO: "1. Panorama actual..." (Inmutable)

    # RESULTADOS DEL LLM
    current_topic: str  # El título generado/refinado por el LLM
    generated_content: str

    # COLAS DE IMÁGENES
    image_prompts: List[ImageRequest]  # Para procesar ahora

    # HISTORIALES
    block_image_history: Annotated[List[str], operator.add]
    block_history: Annotated[List[str], operator.add]

    final_summary: str
    mind_map_prompt: Optional[str]


class OrchestratorState(TypedDict):
    """Estado para el Grafo Padre que orquesta toda la aplicación."""

    blocks_queue: List[str]  # Bloques pendientes
    current_block: str  # Bloque actual

    topics_queue: List[str]  # Temas pendientes del bloque actual
    current_topic_index: int  # Número del tema actual

    block_text_history: List[str]  # Textos acumulados del bloque
    block_image_history: List[str]  # Referencias de imágenes acumuladas

    generate_summary: bool  # Leer del .env
