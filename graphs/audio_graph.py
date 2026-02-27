from langgraph.graph import StateGraph, END
from utils.state import AudioGraphState
from nodes.audio_nodes import generate_script_node, generate_audio_node


def create_audio_app():
    # Inicializamos el grafo con su estado específico
    workflow = StateGraph(AudioGraphState)

    # Añadimos los dos nodos
    workflow.add_node("generate_script_node", generate_script_node)
    workflow.add_node("generate_audio_node", generate_audio_node)

    # Definimos el flujo lineal
    workflow.set_entry_point("generate_script_node")
    workflow.add_edge("generate_script_node", "generate_audio_node")
    workflow.add_edge("generate_audio_node", END)

    return workflow.compile()
