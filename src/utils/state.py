from typing import TypedDict, List, Annotated, Optional
import operator
from .schemas import ImageRequest


class GraphState(TypedDict):
    # La cola de trabajo
    topics_queue: List[str]

    # DATOS DE CONTROL
    current_block: str
    current_topic_index: int  # Ej: 1
    original_topic: str  # "1. Panorama actual..." (Inmutable)
    subtopics: List[str]  # Lista de epígrafes del tema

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

    blocks_queue: List[str]
    current_block: str

    topics_queue: List[
        str
    ]  # Ahora almacenará tuplas o diccionarios, o lo gestionamos en el nodo
    # NOTA: Para no romper la cola simple de strings, mantendremos topics_queue como str
    # y buscaremos los subtemas en el índice cuando procesemos el tema.

    current_topic_index: int
    current_topic_name: str
    current_subtopics: List[str]

    block_text_history: List[str]
    block_image_history: List[str]

    generate_summary: bool
    generate_audio: bool


class AudioGraphState(TypedDict):
    """Estado para el subgrafo generador de audiolibros/clases magistrales."""

    current_block: str
    current_topic: str
    topic_index: int

    # Entradas
    source_text: str  # El texto Markdown del tema ya generado
    image_descriptions: str  # Cadena con los prompts de las imágenes (ej: Ref 5.1...)

    # Salidas
    masterclass_script: str  # El guion generado por el LLM adaptado para ser hablado
    audio_file_path: str  # Ruta donde se guardará el archivo de audio
