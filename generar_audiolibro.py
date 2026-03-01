import os
import wave
import subprocess
from pathlib import Path


def get_wav_duration_ms(file_path: Path) -> int:
    """Lee la duración de un archivo WAV en milisegundos sin cargarlo entero en RAM."""
    try:
        with wave.open(str(file_path), "rb") as w:
            frames = w.getnframes()
            rate = w.getframerate()
            duration_ms = int((frames / float(rate)) * 1000)
            return duration_ms
    except Exception as e:
        print(f"⚠️ Error leyendo {file_path.name}: {e}")
        return 0


def build_audiobook():
    print("📚 Iniciando construcción del Audiolibro...")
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
        "artist=Profesor IA (Gemini)",
        "album=Oposiciones 2026",
        "",
    ]

    current_time_ms = 0
    total_files = 0

    for bloque in bloques:
        # Encontrar y ordenar los audios del bloque
        audios = sorted(bloque.glob("Tema*_Audio_*.wav"))

        for audio in audios:
            total_files += 1
            duration_ms = get_wav_duration_ms(audio)

            if duration_ms == 0:
                continue

            # 1. Añadir al archivo de concatenación (con ruta absoluta para evitar errores)
            abs_path = (
                audio.resolve().as_posix()
            )  # as_posix asegura barras normales '/'
            concat_lines.append(f"file '{abs_path}'")

            # 2. Extraer nombre limpio para el capítulo (Ej: "Tema01_Audio_1. Panorama.wav" -> "1. Panorama")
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
        print("❌ No se encontraron archivos .wav válidos.")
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
        f"\n🚀 Compilando y comprimiendo {total_files} audios... (Esto puede tardar unos minutos)"
    )

    # Comando FFmpeg: concatena, inyecta metadatos, y comprime a AAC (calidad voz 64k)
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
        "aac",  # Compresión moderna estándar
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
        print("\n❌ Error CRÍTICO: No se ha encontrado 'ffmpeg' en tu sistema.")
        print(
            "Por favor, instala FFmpeg (ej: winget install ffmpeg) y reinicia la terminal."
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
