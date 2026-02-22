import os
import re
from langgraph.graph import StateGraph, END
from utils.state import OrchestratorState
from utils.topics_index import OPOSICIONES_INDEX
from utils.tracker import tracker

from graphs.generator_graph import create_app

# Instanciamos el grafo hijo (el que hace el trabajo duro)
child_app = create_app()


def init_orchestrator(state: OrchestratorState):
    """Carga los bloques iniciales y lee la configuración."""
    blocks = list(OPOSICIONES_INDEX.keys())
    summary_flag = os.getenv("GENERATE_BLOCK_SUMMARY", "true").lower() == "true"
    return {"blocks_queue": blocks, "generate_summary": summary_flag}


def prepare_next_block(state: OrchestratorState):
    """Saca un bloque de la cola y prepara su lista de temas."""
    blocks = state["blocks_queue"].copy()
    next_block = blocks.pop(0)
    topics = OPOSICIONES_INDEX[next_block].copy()

    print(f"\n🚀 === BLOQUE: {next_block} === 🚀")

    return {
        "blocks_queue": blocks,
        "current_block": next_block,
        "topics_queue": topics,
        "block_text_history": [],  # Reseteamos historial para el nuevo bloque
        "block_image_history": [],
        "current_topic_index": 0,
    }


def process_topic(state: OrchestratorState):
    """Procesa un tema: recupera del tracker o invoca al grafo hijo."""
    topics = state["topics_queue"].copy()
    topic = topics.pop(0)
    block = state["current_block"]

    # Extraer número del tema
    match = re.search(r"\d+", topic)
    topic_idx = int(match.group()) if match else state["current_topic_index"] + 1

    history_text = state.get("block_text_history", []).copy()
    history_images = state.get("block_image_history", []).copy()

    # --- RECUPERACIÓN ---
    if tracker.is_topic_fully_complete(block, topic):
        print(f"   ✅ Tema {topic_idx} (Oficial) ya completado. Recuperando datos...")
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

    # --- EJECUCIÓN (Llamada al subgrafo) ---
    else:
        print(f"   ▶️  Procesando Tema {topic_idx}: {topic[:40]}...")
        initial_input = {
            "topics_queue": [topic],
            "current_block": block,
            "current_topic_index": topic_idx,
            "original_topic": topic,
            "image_prompts": [],
            "block_image_history": [],
            "block_history": [],
        }

        # Invocamos el subgrafo entero. .invoke() devuelve el estado dict final.
        child_result = child_app.invoke(initial_input)

        # Extraemos los resultados del hijo y los pasamos al historial del padre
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
        "block_text_history": history_text,
        "block_image_history": history_images,
    }


def process_block_summary(state: OrchestratorState):
    """Llama al subgrafo en modo resumen."""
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

    # Invocamos el subgrafo en modo resumen
    child_app.invoke(summary_input)
    return {}


# --- ROUTERS (Deciden qué nodo va después) ---


def router_init(state: OrchestratorState):
    """Después de iniciar, ¿hay bloques por procesar?"""
    return "prepare_next_block" if state["blocks_queue"] else END


def router_topics(state: OrchestratorState):
    """Después de un tema, ¿qué hacemos?"""
    # 1. Si quedan temas en este bloque, procesamos el siguiente
    if state["topics_queue"]:
        return "process_topic"

    # 2. Si no quedan temas, ¿hacemos resumen?
    if state.get("generate_summary", True):
        return "process_block_summary"
    else:
        print(
            f"   ⏭️  Saltando Resumen Global para {state['current_block']} (Configuración)"
        )
        # 3. Si no hacemos resumen, pasamos directamente a evaluar si quedan bloques
        return "prepare_next_block" if state["blocks_queue"] else END


def router_after_summary(state: OrchestratorState):
    """Después del resumen, ¿quedan bloques?"""
    return "prepare_next_block" if state["blocks_queue"] else END


# --- CONSTRUCCIÓN DEL GRAFO PADRE ---
def create_orchestrator():
    workflow = StateGraph(OrchestratorState)

    # 1. Añadimos los NODOS reales
    workflow.add_node("init_orchestrator", init_orchestrator)
    workflow.add_node("prepare_next_block", prepare_next_block)
    workflow.add_node("process_topic", process_topic)
    workflow.add_node("process_block_summary", process_block_summary)

    # 2. Definimos por dónde empieza
    workflow.set_entry_point("init_orchestrator")

    # 3. Definimos las aristas y el enrutado CON MAPAS PARA EL DIAGRAMA

    # Del init vamos a preparar bloque o terminamos
    workflow.add_conditional_edges(
        "init_orchestrator",
        router_init,
        {"prepare_next_block": "prepare_next_block", END: END},  # <--- MAPA
    )

    # De preparar bloque vamos directos a procesar tema
    workflow.add_edge("prepare_next_block", "process_topic")

    # Después de un tema, el router decide (otro tema, resumen, fin o siguiente bloque)
    workflow.add_conditional_edges(
        "process_topic",
        router_topics,
        {
            "process_topic": "process_topic",
            "process_block_summary": "process_block_summary",
            "prepare_next_block": "prepare_next_block",
            END: END,
        },  # <--- MAPA
    )

    # Después del resumen, evaluamos si quedan más bloques
    workflow.add_conditional_edges(
        "process_block_summary",
        router_after_summary,
        {"prepare_next_block": "prepare_next_block", END: END},  # <--- MAPA
    )

    return workflow.compile()
