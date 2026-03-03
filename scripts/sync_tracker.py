import re
from utils.topics_index import OPOSICIONES_INDEX
from utils.tracker import tracker
from utils.file_manager import get_audio_paths


def sync_progress():
    print("🔄 Iniciando sincronización BIDIRECCIONAL de progress.yaml...\n")

    scripts_found = 0
    audios_found = 0
    deleted_entries = 0

    # Recorremos el índice oficial bloque por bloque
    for block_name, topics in OPOSICIONES_INDEX.items():
        for i, topic in enumerate(topics):
            # 1. Extraemos el índice del tema
            match = re.search(r"\d+", topic)
            topic_idx = int(match.group()) if match else i + 1

            # 2. Obtenemos las rutas esperadas (OJO: asume que tu file_manager devuelve .mp3)
            script_path, audio_path = get_audio_paths(block_name, topic_idx, topic)

            # 3. Comprobamos existencia real en disco
            script_exists = script_path.exists() and script_path.stat().st_size > 0
            audio_exists = audio_path.exists() and audio_path.stat().st_size > 0

            # 4. Buscamos la clave real en el tracker
            real_key = tracker.find_topic_key(block_name, topic) or topic

            # Aseguramos la estructura base en el diccionario
            if block_name not in tracker.data:
                tracker.data[block_name] = {}
            if real_key not in tracker.data[block_name]:
                tracker.data[block_name][real_key] = {}

            # 5. Lógica de sincronización estricta
            if script_exists or audio_exists:
                # Si existe al menos uno, forzamos el estado exacto
                status = "done" if (script_exists and audio_exists) else "partial"
                tracker.data[block_name][real_key]["audio"] = {
                    "status": status,
                    "script_file": str(script_path) if script_exists else None,
                    "audio_file": str(audio_path) if audio_exists else None,
                }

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

            else:
                # Si NO existen en disco, pero estaban en el tracker, los borramos
                if "audio" in tracker.data[block_name][real_key]:
                    del tracker.data[block_name][real_key]["audio"]
                    deleted_entries += 1
                    print(
                        f"   🗑️  [Tema {topic_idx:02d}] {topic[:40]}... -> Borrado del tracker (Archivos no encontrados)."
                    )

    # 6. Guardamos los cambios en el disco de una sola vez
    tracker._save()

    print(f"\n🎉 Sincronización terminada con éxito.")
    print(
        f"📊 Resumen: {scripts_found} guiones, {audios_found} audios enlazados y {deleted_entries} registros fantasma borrados."
    )


if __name__ == "__main__":
    sync_progress()
