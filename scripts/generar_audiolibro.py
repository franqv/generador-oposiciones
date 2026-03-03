import os
import json
import subprocess
from pathlib import Path


def get_mp3_duration_ms(file_path: Path) -> int:
    """Lee la duración de un archivo MP3 usando ffprobe (incluido con FFmpeg)."""
    cmd = [
        "ffprobe",
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        str(file_path),
    ]
    try:
        # Ejecutamos ffprobe y capturamos su salida en formato JSON
        result = subprocess.run(
            cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True
        )
        info = json.loads(result.stdout)
        duration_sec = float(info["format"]["duration"])
        return int(duration_sec * 1000)
    except Exception as e:
        print(f"⚠️ Error leyendo duración de {file_path.name}: {e}")
        return 0


def build_audiobook():
    print("📚 Iniciando construcción del Audiolibro a partir de los MP3...")
    base_dir = Path("output_audios")

    if not base_dir.exists():
        print("❌ No se encontró la carpeta output_audios.")
        return

    # Encontrar y ordenar las carpetas de bloques
    bloques = sorted(
        [d for d in base_dir.iterdir() if d.is_dir() and d.name.startswith("Bloque")]
    )

    concat_lines = []
    metadata_lines = [
        ";FFMETADATA1",
        "title=Temario Completo de Oposiciones",
        "artist=Profesor Álvaro (IA)",
        "album=Oposiciones 2026",
        "",
    ]

    current_time_ms = 0
    total_files = 0

    for bloque in bloques:
        # --- CAMBIO AQUÍ: Ahora buscamos archivos .mp3 ---
        audios = sorted(bloque.glob("Tema*_Audio_*.mp3"))

        for audio in audios:
            total_files += 1
            duration_ms = get_mp3_duration_ms(audio)

            if duration_ms == 0:
                continue

            # 1. Añadir al archivo de concatenación (con ruta absoluta para evitar errores)
            abs_path = (
                audio.resolve().as_posix()
            )  # as_posix asegura barras normales '/'
            concat_lines.append(f"file '{abs_path}'")

            # 2. Extraer nombre limpio para el capítulo (Ej: "Tema01_Audio_1. Panorama.mp3" -> "1. Panorama")
            clean_title = audio.stem.split("_Audio_")[-1]
            chapter_title = f"{bloque.name} - {clean_title}"

            # 3. Añadir metadatos del capítulo
            metadata_lines.append("[CHAPTER]")
            metadata_lines.append("TIMEBASE=1/1000")
            metadata_lines.append(f"START={current_time_ms}")
            current_time_ms += duration_ms
            metadata_lines.append(f"END={current_time_ms}")
            metadata_lines.append(f"title={chapter_title}")
            metadata_lines.append("")

            print(
                f"   ➕ Añadido a la cola: {chapter_title} ({duration_ms / 60000:.1f} min)"
            )

    if total_files == 0:
        print("❌ No se encontraron archivos .mp3 válidos.")
        return

    # Guardar archivos temporales para FFmpeg
    concat_file = Path("temp_concat.txt")
    metadata_file = Path("temp_metadata.txt")
    output_file = Path("Temario_Audiolibro.m4b")

    with open(concat_file, "w", encoding="utf-8") as f:
        f.write("\n".join(concat_lines))

    with open(metadata_file, "w", encoding="utf-8") as f:
        f.write("\n".join(metadata_lines))

    print(
        f"\n🚀 Compilando y empaquetando {total_files} audios... (Esto puede tardar unos minutos)"
    )

    # Comando FFmpeg: concatena MP3s, inyecta metadatos, y comprime a AAC (formato M4B)
    ffmpeg_cmd = [
        "ffmpeg",
        "-y",  # Sobrescribir si existe
        "-f",
        "concat",  # Formato concatenación
        "-safe",
        "0",  # Permitir rutas absolutas
        "-i",
        str(concat_file),
        "-i",
        str(metadata_file),
        "-map_metadata",
        "1",  # Usar metadatos del archivo 2 (índice 1)
        "-c:a",
        "aac",  # Compresión moderna estándar (necesaria para m4b)
        "-b:a",
        "64k",  # Bitrate perfecto para voz
        str(output_file),
    ]

    try:
        subprocess.run(
            ffmpeg_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT
        )
        print(
            f"\n🎉 ¡Audiolibro completado con éxito! Guardado como: {output_file.name}"
        )
    except FileNotFoundError:
        print(
            "\n❌ Error CRÍTICO: No se ha encontrado 'ffmpeg' o 'ffprobe' en tu sistema."
        )
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error de FFmpeg al compilar el audio. Código: {e.returncode}")
    finally:
        # Limpieza de temporales
        if concat_file.exists():
            concat_file.unlink()
        if metadata_file.exists():
            metadata_file.unlink()


if __name__ == "__main__":
    build_audiobook()
