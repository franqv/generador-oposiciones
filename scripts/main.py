import os
from dotenv import load_dotenv
from graphs.orchestrator_graph import create_orchestrator

load_dotenv()


def main():
    print("🤖 Iniciando Generador de Oposiciones...")

    # 1. Leemos la configuración desde el .env (o forzamos variables aquí)
    gen_summary = os.getenv("GENERATE_BLOCK_SUMMARY", "true").lower() == "true"
    gen_audio = (
        os.getenv("GENERATE_AUDIO", "false").lower() == "true"
    )  # Por defecto false si no existe

    orchestrator = create_orchestrator()

    # 2. Estado inicial (AHORA SÍ PASAMOS LA CONFIGURACIÓN)
    initial_state = {
        "blocks_queue": [],
        "current_block": "",
        "topics_queue": [],
        "current_topic_index": 0,  # Empieza en 0, el primer tema lo subirá a 1
        "current_topic_name": "",
        "block_text_history": [],
        "block_image_history": [],
        "generate_summary": gen_summary,
        "generate_audio": gen_audio,
    }

    # 3. Lanzamos el proceso completo
    orchestrator.invoke(initial_state)

    print("\n✅ Proceso completado exitosamente.")


if __name__ == "__main__":
    main()
