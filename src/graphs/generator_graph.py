from langgraph.graph import StateGraph, END
from utils.state import GraphState
from nodes.topic_node import generate_topic_node
from nodes.image_node import generate_images_node
from nodes.summary_node import generate_summary_node


def decide_next_step(state: GraphState):
    # 1. Si venimos con flag de resumen, vamos directo al resumen
    if state.get("final_summary") == "True":
        return "summary_node"

    # 2. Si la cola está vacía, terminamos
    if not state["topics_queue"]:
        return END

    # 3. Flujo normal de temas
    return "topic_node"


def create_app():
    workflow = StateGraph(GraphState)

    workflow.add_node("topic_node", generate_topic_node)
    workflow.add_node("image_node", generate_images_node)
    workflow.add_node("summary_node", generate_summary_node)

    # Entry Point Condicional
    workflow.set_conditional_entry_point(
        decide_next_step,
        {"topic_node": "topic_node", "summary_node": "summary_node", END: END},
    )

    # --- FLUJOS ---

    # 1. Ciclo Normal: Tema -> Imagen -> Fin (el bucle main lo repite)
    workflow.add_edge("topic_node", "image_node")
    workflow.add_edge("image_node", END)

    # 2. Ciclo Resumen (CORRECCIÓN AQUÍ): Resumen -> Imagen -> Fin
    # Antes tenías: workflow.add_edge("summary_node", END)
    workflow.add_edge("summary_node", "image_node")

    return workflow.compile()
