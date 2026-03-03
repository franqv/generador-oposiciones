import os
import re
from pathlib import Path

# Mapa de romanos a enteros para las carpetas
ROMAN_MAP = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8}


def get_block_folder_name(block_full_name: str) -> str:
    """
    Convierte 'Bloque IV: Algoritmia...' en 'Bloque04'.
    """
    match = re.search(r"Bloque ([IVX]+):", block_full_name)
    if match:
        roman = match.group(1)
        number = ROMAN_MAP.get(roman, 0)
        return f"Bloque{number:02d}"

    # Fallback numérico directo
    match_num = re.search(r"Bloque (\d+)", block_full_name)
    if match_num:
        number = int(match_num.group(1))
        return f"Bloque{number:02d}"

    return "Bloque_General"


def ensure_block_folder(block_name: str) -> Path:
    """Crea la carpeta output/Bloque0X si no existe."""
    folder_name = get_block_folder_name(block_name)
    path = Path("output") / folder_name
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_image_path(block_name: str, filename: str) -> Path:
    """Devuelve la ruta donde se debe guardar la imagen."""
    folder = ensure_block_folder(block_name)
    img_folder = folder / "img"
    img_folder.mkdir(exist_ok=True)
    return img_folder / filename


def _sanitize_content(content: str) -> str:
    """
    Arregla el formato del texto recibido del LLM.
    """
    if not content:
        return ""
    fixed_content = content.replace("\\n", "\n")
    fixed_content = fixed_content.replace('\\"', '"')
    return fixed_content


def sanitize_filename(filename: str) -> str:
    """
    LIMPIEZA TÉCNICA (Helper):
    Solo se encarga de eliminar caracteres prohibidos por el sistema operativo
    y limpiar espacios o longitudes excesivas.
    """
    # 1. Reemplazamos los dos puntos (:) y otros caracteres ilegales por guiones
    safe_name = re.sub(r'[\\/*?:"<>|]', "-", filename)

    # 2. Eliminamos saltos de línea y tabulaciones
    safe_name = safe_name.replace("\n", " ").replace("\r", "").replace("\t", " ")

    # 3. Eliminamos espacios múltiples
    safe_name = re.sub(r"\s+", " ", safe_name).strip()

    # 4. Eliminamos puntos finales
    safe_name = safe_name.rstrip(".")

    # 5. Limitamos longitud (100 chars es seguro)
    if len(safe_name) > 100:
        safe_name = safe_name[:100].rstrip()

    return safe_name


def _format_topic_filename(raw_title: str) -> str:
    """
    Da formato final al nombre del archivo usando la limpieza técnica.
    Mantiene la estructura que tú definiste en topic_node (Tema XX...).
    """
    # 1. Limpieza técnica de caracteres ilegales (Lo que arregla el fallo de Windows)
    clean_name = sanitize_filename(raw_title)

    # 2. Aseguramos la extensión .md
    if not clean_name.lower().endswith(".md"):
        return f"{clean_name}.md"

    return clean_name


def save_markdown(block_name: str, raw_filename: str, content: str):
    """
    Guarda el contenido en Markdown usando _format_topic_filename.
    """
    folder = ensure_block_folder(block_name)

    # 1. Usamos TU función de formato (que ahora usa sanitize internamente)
    final_filename = _format_topic_filename(raw_filename)

    # 2. Limpieza del contenido
    clean_content = _sanitize_content(content)

    # 3. Chequeo de seguridad
    if not clean_content or len(clean_content.strip()) == 0:
        print(
            f"      ⚠️  ERROR CRÍTICO: Contenido vacío. No se guardará: {final_filename}"
        )
        return None

    file_path = folder / final_filename

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(clean_content)
        print(f"      💾 Guardado texto en: {file_path}")
        return file_path

    except OSError as e:
        print(f"      ❌ Error del Sistema de Archivos guardando {final_filename}: {e}")
        # Fallback de emergencia
        try:
            simple_name = f"Tema_Rescatado_{final_filename[:10]}.md"
            with open(folder / simple_name, "w", encoding="utf-8") as f:
                f.write(clean_content)
            print(f"      ✅ Guardado con nombre simplificado: {simple_name}")
            return folder / simple_name
        except:
            return None


def ensure_audio_folder(block_name: str) -> Path:
    """Crea la carpeta output_audios/Bloque0X si no existe."""
    folder_name = get_block_folder_name(block_name)  # Reutilizamos tu lógica de nombres
    path = Path("output_audios") / folder_name
    path.mkdir(parents=True, exist_ok=True)
    return path


def get_audio_paths(
    block_name: str, topic_index: int, clean_topic_name: str
) -> tuple[Path, Path]:
    """
    Devuelve las rutas para el guion (.txt) y el audio final (.wav).
    """
    folder = ensure_audio_folder(block_name)

    # Usamos tu sanitize_filename para limpiar el nombre
    safe_name = sanitize_filename(clean_topic_name)

    script_filename = f"Tema{topic_index:02d}_Guion_{safe_name}.txt"

    # --- CAMBIO AQUÍ: Cambiamos .mp3 por .wav ---
    audio_filename = f"Tema{topic_index:02d}_Audio_{safe_name}.mp3"
    # audio_filename = f"Tema{topic_index:02d}_Audio_{safe_name}.wav"

    return folder / script_filename, folder / audio_filename
