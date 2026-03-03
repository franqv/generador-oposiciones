import os
from pathlib import Path

def load_prompt(filename: str) -> str:
    """
    Carga el contenido de un archivo de texto desde la carpeta 'prompts'.
    """
    # Busca la carpeta 'prompts' subiendo dos niveles desde este archivo
    base_path = Path(__file__).parent.parent / "prompts"
    file_path = base_path / filename
    
    if not file_path.exists():
        raise FileNotFoundError(f"El prompt no existe: {file_path}")
        
    with open(file_path, "r", encoding="utf-8") as f:
        return f.read()