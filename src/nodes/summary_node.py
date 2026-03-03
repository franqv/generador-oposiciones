from langchain_core.prompts import ChatPromptTemplate
from utils.config import get_gemini_text_model
from utils.state import GraphState
from utils.schemas import BlockSummaryOutput
from utils.prompt_loader import load_prompt
from utils.file_manager import save_markdown


def generate_summary_node(state: GraphState):
    print(f"--- 🧠 Generando Resumen del Bloque: {state['current_block']} ---")

    system_prompt_text = load_prompt("block_summarizer.txt")

    # Unimos el historial de texto
    context = "\n\n".join(state["block_history"])

    # CORRECCIÓN: Usamos la nueva variable de historial (que ya son strings)
    # No hace falta list comprehension porque en main ya guardamos strings
    all_images_text = "\n\n".join(state["block_image_history"])

    llm = get_gemini_text_model()
    structured_llm = llm.with_structured_output(BlockSummaryOutput)

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", system_prompt_text),
            ("human", "Resumen del bloque '{block}' basado en:\n{context}"),
            (
                "human",
                "Esta es la lista de descripciones visuales del bloque: {image_prompts}",
            ),
        ]
    )

    chain = prompt | structured_llm
    result: BlockSummaryOutput = chain.invoke(
        {
            "block": state["current_block"],
            "context": context,
            "image_prompts": all_images_text,  # Pasamos el texto acumulado correcto
        }
    )

    # ... (Guardado igual que antes) ...
    filename = f"Resumen_{state['current_block'].split(':')[0].replace(' ', '')}"
    save_markdown(state["current_block"], filename, result.summary_markdown)

    return {
        "final_summary": result.summary_markdown,
        "mind_map_prompt": result.mind_map_prompt,
    }
