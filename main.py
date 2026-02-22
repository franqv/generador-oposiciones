from dotenv import load_dotenv
from graphs.orchestrator_graph import create_orchestrator

load_dotenv()


def main():
    print("🤖 Iniciando Generador de Oposiciones...")

    # 1. Creamos el grafo orquestador
    orchestrator = create_orchestrator()

    # 2. Estado inicial vacío (el orquestador se auto-rellena en el init_node)
    initial_state = {
        "blocks_queue": [],
        "current_block": "",
        "topics_queue": [],
        "current_topic_index": 60,
        "block_text_history": [],
        "block_image_history": [],
        "generate_summary": True,
    }

    # 3. Lanzamos el proceso completo
    orchestrator.invoke(initial_state)

    print("\n✅ Proceso completado exitosamente.")


if __name__ == "__main__":
    main()
