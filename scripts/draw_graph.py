import os
from pathlib import Path
from graphs.orchestrator_graph import create_orchestrator
from graphs.generator_graph import create_app


def draw_my_graphs():
    print("🎨 Generando diagramas de LangGraph...")

    # Crear carpeta de documentación si no existe
    doc_folder = Path("documentation")
    doc_folder.mkdir(exist_ok=True)

    # 1. Grafo Padre (Orquestador)
    try:
        orchestrator = create_orchestrator()
        png_data = orchestrator.get_graph().draw_mermaid_png()

        path_orq = doc_folder / "diagrama_orquestador.png"
        with open(path_orq, "wb") as f:
            f.write(png_data)
        print(f"   ✅ Guardado: {path_orq}")
    except Exception as e:
        print(f"   ❌ Error generando el orquestador: {e}")

    # 2. Grafo Hijo (Generador de Temas)
    try:
        generator = create_app()
        png_data = generator.get_graph().draw_mermaid_png()

        path_gen = doc_folder / "diagrama_generador.png"
        with open(path_gen, "wb") as f:
            f.write(png_data)
        print(f"   ✅ Guardado: {path_gen}")
    except Exception as e:
        print(f"   ❌ Error generando el generador: {e}")


if __name__ == "__main__":
    draw_my_graphs()
