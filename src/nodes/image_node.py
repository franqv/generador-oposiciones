import os
import re
from utils.state import GraphState
from utils.file_manager import get_image_path, get_block_folder_name
from utils.config import get_google_image_model
from utils.tracker import tracker


def generate_images_node(state: GraphState):
    # 1. Cargar configuración del modelo
    try:
        image_model = get_google_image_model()
    except Exception as e:
        print(f"❌ Error configuración imagen: {e}")
        return {}

    # 2. Determinar si es Resumen de Bloque o Tema Normal
    # Verificamos si la cola está vacía Y si el flag de resumen es explícitamente "True"
    is_block_summary = not state.get("topics_queue")

    prompts = []
    file_prefix = ""
    current_topic_key = ""  # Para el tracker

    if is_block_summary:
        print("--- 🎨 Preparando Mapa Mental del Bloque ---")
        folder_name = get_block_folder_name(state["current_block"])

        # Extracción segura del número del bloque usando Regex
        # Busca el primer dígito en "Bloque 01", "01_Bloque", etc.
        match = re.search(r"\d+", folder_name)
        block_num = int(match.group()) if match else 0

        file_prefix = f"B{block_num:02d}_Map"

        # Obtenemos el prompt (si existe)
        raw_prompt = state.get("mind_map_prompt")
        if raw_prompt:
            prompts = [raw_prompt]
        else:
            print("   ⚠️ No se encontró prompt para el mapa mental.")

    else:
        # LÓGICA DE TEMA NORMAL
        topic_idx = state["current_topic_index"]
        file_prefix = f"T{topic_idx:02d}"  # Ej: T01

        # Usamos el título original para asegurar consistencia en el tracker
        current_topic_key = state.get(
            "original_topic", state.get("current_topic", "Unknown")
        )

        # Extraemos el texto de los objetos ImageRequest
        prompts = [req.prompt for req in state["image_prompts"]]

        print(
            f"--- 🎨 Generando {len(prompts)} imágenes para Tema {topic_idx:02d} (ID: {file_prefix}) ---"
        )

    generated_paths = []

    # 3. Bucle de Generación
    for i, prompt_text in enumerate(prompts):
        if not prompt_text:
            continue

        # Nombre del archivo: T01_1.png o B01_Map_1.png
        filename = f"{file_prefix}_{i + 1}.png"
        file_path = get_image_path(state["current_block"], filename)

        # A. Chequeo si ya existe en disco
        if file_path.exists():
            print(f"   ⏭️  Existe: {filename}")
            generated_paths.append(str(file_path))

            # Sincronizar tracker solo si es un tema (el resumen no se trackea igual)
            if not is_block_summary:
                tracker.update_image_status(
                    state["current_block"], current_topic_key, i, str(file_path)
                )
            continue

        # B. Generación con la API
        print(f"   -> Solicitando: {filename}")
        try:
            image_bytes = image_model.generate(prompt_text)

            if image_bytes:
                with open(file_path, "wb") as f:
                    f.write(image_bytes)
                print(f"      ✅ Guardada: {filename}")
                generated_paths.append(str(file_path))

                if not is_block_summary:
                    tracker.update_image_status(
                        state["current_block"], current_topic_key, i, str(file_path)
                    )
            else:
                print("      ⚠️ Fallo generación (bytes vacíos).")

        except Exception as e:
            print(f"      ❌ Error generando imagen {filename}: {e}")

    return {"generated_images": generated_paths}
