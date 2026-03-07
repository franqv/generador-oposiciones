import os
import re
from langgraph.graph import StateGraph, END
from utils.state import OrchestratorState
from utils.topics_index import OPOSICIONES_INDEX
from utils.tracker import tracker
from utils.file_manager import get_audio_paths

from graphs.generator_graph import create_app
from graphs.audio_graph import create_audio_app  # <--- NUEVO IMPORT

# Instanciamos los grafos hijos
child_app = create_app()
audio_app = create_audio_app()  # <--- NUEVA INSTANCIA


def init_orchestrator(state: OrchestratorState):
    """Solo carga los bloques, respeta la configuración que viene del main."""
    blocks = list(OPOSICIONES_INDEX.keys())
    return {"blocks_queue": blocks}


def prepare_next_block(state: OrchestratorState):
    blocks = state["blocks_queue"].copy()
    next_block = blocks.pop(0)

    # --- CAMBIO PARA SOPORTAR SUBTEMAS ---
    # El índice puede devolver una lista de strings (viejo) o un diccionario (nuevo)
    raw_topics = OPOSICIONES_INDEX[next_block]

    if isinstance(raw_topics, dict):
        # Si es diccionario, sacamos las claves (los títulos de los temas)
        topics = list(raw_topics.keys())
    else:
        # Si es lista, la copiamos tal cual
        topics = raw_topics.copy()
    # -------------------------------------

    print(f"\n🚀 === BLOQUE: {next_block} === 🚀")

    return {
        "blocks_queue": blocks,
        "current_block": next_block,
        "topics_queue": topics,
        "block_text_history": [],
        "block_image_history": [],
        "current_topic_name": "",
        # ELIMINADO: "current_topic_index": 0 (Para que no rompa la continuidad)
    }


def process_topic(state: OrchestratorState):
    topics = state["topics_queue"].copy()
    topic = topics.pop(0)
    block = state["current_block"]

    # --- EXTRACCIÓN DE SUBTEMAS ---
    # Buscamos en el índice original si este tema tiene subapartados
    block_data = OPOSICIONES_INDEX[block]
    subtopics_list = []

    if isinstance(block_data, dict) and topic in block_data:
        subtopics_list = block_data[topic]
    # ------------------------------

    match = re.search(r"\d+", topic)
    topic_idx = int(match.group()) if match else state["current_topic_index"] + 1

    history_text = state.get("block_text_history", []).copy()
    history_images = state.get("block_image_history", []).copy()

    # --- RECUPERACIÓN ---
    if tracker.is_topic_fully_complete(block, topic):
        print(
            f"   ✅ Tema {topic_idx} completado. Recuperando datos de texto e imágenes..."
        )
        topic_data = tracker.get_topic_data(block, topic)

        md_path = topic_data.get("md_file")
        if md_path and isinstance(md_path, str) and os.path.exists(md_path):
            try:
                with open(md_path, "r", encoding="utf-8") as f:
                    history_text.append(f.read())
            except:
                pass

        images_data_yaml = topic_data.get("images", [])
        for i, img_entry in enumerate(images_data_yaml, 1):
            if "prompt" in img_entry:
                ref_id = f"{topic_idx}.{i}"
                titulo = img_entry.get("title", "Figura recuperada")
                entry = f"ID Referencia: {ref_id} | Título: {titulo} | Contenido visual: {img_entry['prompt']}"
                history_images.append(entry)

    # --- EJECUCIÓN ---
    else:
        print(f"   ▶️  Procesando Tema {topic_idx}: {topic[:40]}...")
        initial_input = {
            "topics_queue": [topic],
            "current_block": block,
            "current_topic_index": topic_idx,
            "original_topic": topic,
            "subtopics": subtopics_list,  # <--- PASAMOS LOS SUBTEMAS AL HIJO
            "image_prompts": [],
            "block_image_history": [],
            "block_history": [],
        }

        child_result = child_app.invoke(initial_input)

        if child_result.get("generated_content"):
            history_text.append(child_result["generated_content"])

        if child_result.get("image_prompts"):
            for i, img_req in enumerate(child_result["image_prompts"], 1):
                ref_id = f"{topic_idx}.{i}"
                titulo = img_req.location_ref if img_req.location_ref else "Figura"
                entry = f"ID Referencia: {ref_id} | Título: {titulo} | Contenido visual: {img_req.prompt}"
                history_images.append(entry)

    return {
        "topics_queue": topics,
        "current_topic_index": topic_idx,
        "current_topic_name": topic,  # <--- Guardamos el nombre para pasarlo al audio
        "current_subtopics": subtopics_list,  # <--- Guardamos en estado por si acaso
        "block_text_history": history_text,
        "block_image_history": history_images,
    }


# --- NODO: PROCESAR AUDIO ---
def process_audio(state: OrchestratorState):
    block = state["current_block"]
    topic = state["current_topic_name"]
    topic_idx = state["current_topic_index"]

    if not state.get("generate_audio", True):
        print(
            f"   ⏭️  Saltando generación de audio para el Tema {topic_idx} (Desactivado en main/.env)"
        )
        return {}

    # 1. Comprobar si ya existe
    if tracker.is_audio_complete(block, topic):
        print(f"   ✅ Audio del Tema {topic_idx} ya completado. Saltando...")
        return {}

    # --- CORRECCIÓN 1: OBTENCIÓN ROBUSTA DEL TEXTO ---
    source_text = ""
    topic_data = tracker.get_topic_data(block, topic)
    md_path = topic_data.get("md_file")

    # Intentamos leerlo directamente del archivo Markdown ya generado en el disco
    if md_path and os.path.exists(md_path):
        try:
            with open(md_path, "r", encoding="utf-8") as f:
                source_text = f.read()
        except Exception as e:
            print(f"   ❌ Error leyendo fichero MD: {e}")

    # Si falló (ej. no se había guardado en el tracker), usamos el buffer del historial
    if not source_text and state.get("block_text_history"):
        source_text = state["block_text_history"][-1]

    # Si definitivamente está vacío, abortamos para no gastar tokens llamando a Gemini a lo tonto
    if not source_text or not source_text.strip():
        print(
            f"   ❌ Error CRÍTICO: El texto del tema está vacío. Imposible generar audio."
        )
        return {}
    # ------------------------------------------------

    # 2. Preparar descripciones visuales
    prefix = f"ID Referencia: {topic_idx}."
    topic_images = [
        img for img in state["block_image_history"] if img.startswith(prefix)
    ]
    image_descriptions = "\n".join(topic_images)

    audio_input = {
        "current_block": block,
        "current_topic": topic,
        "topic_index": topic_idx,
        "source_text": source_text,
        "image_descriptions": image_descriptions,
        "masterclass_script": "",
        "audio_file_path": "",
    }

    # 3. Invocar al subgrafo (Y nos guardamos el resultado)
    print(f"   ▶️  Iniciando Subgrafo de Audio para Tema {topic_idx}...")
    audio_result = audio_app.invoke(audio_input)

    # --- CORRECCIÓN DEFINITIVA: GUARDADO CONSCIENTE ---
    script_path, audio_path = get_audio_paths(block, topic_idx, topic)

    script_exists = script_path.exists() and script_path.stat().st_size > 0
    audio_exists = audio_path.exists() and audio_path.stat().st_size > 0

    if script_exists or audio_exists:
        tracker.update_audio_status(
            block,
            topic,
            script_path=str(script_path) if script_exists else None,
            audio_path=str(audio_path) if audio_exists else None,
        )
        if audio_exists:
            print(f"   💾 Progreso del audio y guion registrado en el tracker.")
        else:
            print(f"   💾 Progreso del guion registrado (Audio pendiente o fallido).")
    else:
        print(f"   ⚠️ Hubo un problema general, ni guion ni audio se generaron.")
    # --------------------------------------------------

    return {}

    # --- CORRECCIÓN 2: ACTUALIZACIÓN SEGURA DEL TRACKER ---
    final_audio_path = audio_result.get("audio_file_path", "")

    # Solo marcamos como completado si el subgrafo nos devuelve una ruta de audio válida
    # y además confirmamos que ese archivo se ha creado físicamente en el disco.
    if final_audio_path and os.path.exists(final_audio_path):
        script_path, audio_path = get_audio_paths(block, topic_idx, topic)
        tracker.update_audio_status(block, topic, str(script_path), str(audio_path))
        print(f"   💾 Progreso del audio registrado en el tracker.")
    else:
        print(
            f"   ⚠️ Hubo un problema, el audio no se generó. No se actualizará el tracker."
        )
    # ------------------------------------------------------

    return {}


def process_block_summary(state: OrchestratorState):
    block = state["current_block"]
    print(f"   🧠 Generando Resumen Global para {block}...")

    clean_text_history = [str(txt) for txt in state["block_text_history"] if txt]

    summary_input = {
        "topics_queue": [],
        "current_block": block,
        "current_topic_index": 0,
        "final_summary": "True",
        "original_topic": "RESUMEN_BLOQUE",
        "image_prompts": [],
        "block_history": clean_text_history,
        "block_image_history": state["block_image_history"],
    }

    child_app.invoke(summary_input)
    return {}


# --- ROUTERS ACTUALIZADOS ---
def router_init(state: OrchestratorState):
    return "prepare_next_block" if state["blocks_queue"] else END


def router_topics(state: OrchestratorState):
    if state["topics_queue"]:
        return "process_topic"

    if state.get("generate_summary", True):
        return "process_block_summary"
    else:
        print(
            f"   ⏭️  Saltando Resumen Global para {state['current_block']} (Configuración)"
        )
        return "prepare_next_block" if state["blocks_queue"] else END


def router_after_summary(state: OrchestratorState):
    return "prepare_next_block" if state["blocks_queue"] else END


# --- CONSTRUCCIÓN DEL GRAFO ---
def create_orchestrator():
    workflow = StateGraph(OrchestratorState)

    workflow.add_node("init_orchestrator", init_orchestrator)
    workflow.add_node("prepare_next_block", prepare_next_block)
    workflow.add_node("process_topic", process_topic)
    workflow.add_node("process_audio", process_audio)  # <--- NODO AÑADIDO
    workflow.add_node("process_block_summary", process_block_summary)

    workflow.set_entry_point("init_orchestrator")

    workflow.add_conditional_edges(
        "init_orchestrator",
        router_init,
        {"prepare_next_block": "prepare_next_block", END: END},
    )
    workflow.add_edge("prepare_next_block", "process_topic")

    # Después de procesar el tema crudo, SIEMPRE vamos a procesar su audio
    workflow.add_edge("process_topic", "process_audio")  # <--- NUEVA RUTA LINEAL

    # Después del audio, el router decide a dónde ir (otro tema o resumen)
    workflow.add_conditional_edges(
        "process_audio",
        router_topics,
        {
            "process_topic": "process_topic",
            "process_block_summary": "process_block_summary",
            "prepare_next_block": "prepare_next_block",
            END: END,
        },
    )

    workflow.add_conditional_edges(
        "process_block_summary",
        router_after_summary,
        {"prepare_next_block": "prepare_next_block", END: END},
    )

    return workflow.compile()
