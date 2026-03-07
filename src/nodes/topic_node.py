import re
from langchain_core.prompts import ChatPromptTemplate
from utils.config import get_gemini_text_model
from utils.state import GraphState
from utils.schemas import TopicOutput, ImageRequest
from utils.prompt_loader import load_prompt
from utils.file_manager import save_markdown
from utils.tracker import tracker


def generate_topic_node(state: GraphState):
    if not state["topics_queue"]:
        return {}

    # DATOS DE ENTRADA
    # Usamos el original para la lógica de archivos
    original_topic_str = state["original_topic"]
    block = state["current_block"]
    topic_idx = state["current_topic_index"]
    subtopics = state.get("subtopics", [])  # <--- RECUPERAMOS SUBTEMAS

    # 1. Construcción del Nombre de Archivo "Canónico"
    # Quitamos el número que venga en el string original para poner el nuestro formateado
    # Ej: transforma "1. Panorama..." en "Panorama..."
    clean_original_title = re.sub(
        r"^(\d+[\.\:\-\)\s]+|Tema\s*\d+)", "", original_topic_str
    ).strip()

    # Nombre final del archivo: "Tema 01. Panorama..."
    final_filename_title = f"Tema {topic_idx:02d}. {clean_original_title}"

    print(f"--- 🔍 Analizando estado: {final_filename_title} ---")

    # 2. TRACKER CHECK (Usando el título original para buscar)
    saved_data = tracker.get_topic_data(block, original_topic_str)

    if saved_data.get("status_text") == "done":
        print("   ⏩ Texto ya generado. Recuperando...")
        restored_prompts = []
        for img_entry in saved_data.get("images", []):
            restored_prompts.append(
                ImageRequest(prompt=img_entry["prompt"], location_ref="Restored")
            )

        content_md = ""
        file_path = saved_data.get("md_file", "")
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content_md = f.read()
        except Exception:
            content_md = ""

        return {
            "original_topic": original_topic_str,  # Mantenemos
            "current_topic": final_filename_title,  # Actualizamos al nombre limpio
            "generated_content": content_md,
            "image_prompts": restored_prompts,
            "block_history": [content_md] if content_md else [],
            "current_topic_index": topic_idx,
        }

    # 3. GENERACIÓN
    print("   📝 Generando con Gemini 3 Pro...")
    system_prompt_text = load_prompt("topic_generator.txt")
    llm = get_gemini_text_model()
    structured_llm = llm.with_structured_output(TopicOutput)

    # --- LÓGICA DE SUBTEMAS EN EL PROMPT ---
    human_msg = f"Desarrolla el tema oficial nº {topic_idx}: '{original_topic_str}'. \nContexto del bloque: {block}"

    if subtopics and len(subtopics) > 0:
        subtopics_formatted = "\n".join([f"- {st}" for st in subtopics])
        human_msg += f"\n\n📋 PUNTOS OBLIGATORIOS A TRATAR (ÍNDICE OFICIAL):\n{subtopics_formatted}\n\nAsegúrate de cubrir cada uno de estos epígrafes con detalle."
    # ---------------------------------------

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt_text),
            # Le pasamos el string original (y los subtemas si existen)
            (
                "human",
                human_msg,
            ),
        ]
    )

    chain = prompt | structured_llm

    # Pasamos las variables aunque en este caso van inyectadas en el string human_msg
    # pero mantenemos el dict por si usas variables {var} en el prompt
    result: TopicOutput = chain.invoke(
        {"topic": original_topic_str, "current_block": block}
    )

    # --- 🟢 INYECCIÓN DE CONCEPTOS CLAVE ---
    # Si el modelo ha generado conceptos clave, los añadimos al final del markdown.
    if result.key_concepts:
        concepts_md = "\n\n## 🔑 Conceptos Clave y Definiciones\n"
        for concept in result.key_concepts:
            concepts_md += f"- **{concept}**\n"

        # Pegamos esto al contenido principal
        # Así se guardará en el fichero Y se pasará al historial del resumen
        result.content_markdown += concepts_md

    # 4. GUARDADO
    # Usamos 'final_filename_title' (calculado por nosotros) para el nombre del archivo.
    # El contenido (result.content_markdown) tendrá el título que haya puesto el LLM dentro.
    real_path = save_markdown(
        state["current_block"], final_filename_title, result.content_markdown
    )

    if not real_path:
        from utils.file_manager import ensure_block_folder

        folder = ensure_block_folder(state["current_block"])
        real_path = folder / f"{final_filename_title}.md"

    # Actualizar Tracker
    images_metadata = []
    for img in result.image_requests:
        images_metadata.append(
            {
                "prompt": img.prompt,
                "title": img.location_ref if img.location_ref else "Figura",
            }
        )

    # Llamada al tracker con la nueva estructura
    tracker.update_text_status(
        block=block,
        topic=original_topic_str,
        md_path=str(real_path),
        images_data=images_metadata,
    )

    return {
        "original_topic": original_topic_str,
        "current_topic": final_filename_title,  # Pasamos el nombre limpio al nodo de imagen
        "generated_content": result.content_markdown,
        "image_prompts": result.image_requests,
        "block_history": [result.content_markdown],
        "current_topic_index": topic_idx,
    }
