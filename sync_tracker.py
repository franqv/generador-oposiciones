import re
from utils.topics_index import OPOSICIONES_INDEX
from utils.tracker import tracker
from utils.file_manager import get_audio_paths


def sync_progress():
    print("🔄 Iniciando sincronización de progress.yaml con los archivos reales...\n")

    scripts_found = 0
    audios_found = 0

    # Recorremos el índice oficial bloque por bloque
    for block_name, topics in OPOSICIONES_INDEX.items():
        for i, topic in enumerate(topics):
            # 1. Extraemos el índice del tema (igual que hace el orquestador)
            match = re.search(r"\d+", topic)
            topic_idx = int(match.group()) if match else i + 1

            # 2. Obtenemos las rutas esperadas usando tu file_manager
            script_path, audio_path = get_audio_paths(block_name, topic_idx, topic)

            # 3. Comprobamos si los archivos realmente existen y no están vacíos
            script_exists = script_path.exists() and script_path.stat().st_size > 0
            audio_exists = audio_path.exists() and audio_path.stat().st_size > 0

            # 4. Si encontramos algo, actualizamos el tracker
            if script_exists or audio_exists:
                tracker.update_audio_status(
                    block_name,
                    topic,
                    script_path=str(script_path) if script_exists else None,
                    audio_path=str(audio_path) if audio_exists else None,
                )

                if script_exists:
                    scripts_found += 1
                if audio_exists:
                    audios_found += 1

                estado = (
                    "Guion y Audio"
                    if (script_exists and audio_exists)
                    else ("Solo Guion" if script_exists else "Solo Audio")
                )
                print(
                    f"   ✅ [Tema {topic_idx:02d}] {topic[:40]}... -> Restaurado: {estado}"
                )

    print(f"\n🎉 Sincronización terminada con éxito.")
    print(
        f"📊 Resumen: {scripts_found} guiones y {audios_found} audios consolidados en progress.yaml."
    )


if __name__ == "__main__":
    sync_progress()
