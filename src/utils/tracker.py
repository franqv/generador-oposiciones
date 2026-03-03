import yaml
import os
import re
from typing import Dict, Any, List
from fuzzywuzzy import fuzz  # Opcional, pero recomendada para matching de texto

TRACKER_FILE = "progress.yaml"


class ProgressTracker:
    def __init__(self):
        self.file_path = TRACKER_FILE
        self.data = self._load()

    def _load(self) -> Dict:
        if not os.path.exists(self.file_path):
            return {}
        with open(self.file_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}

    def _save(self):
        with open(self.file_path, "w", encoding="utf-8") as f:
            yaml.dump(self.data, f, allow_unicode=True, default_flow_style=False)

    def find_topic_key(self, block: str, topic_input: str) -> str:
        """
        Intenta encontrar la clave correcta en el YAML para un tema dado.
        Maneja diferencias como '1. Panorama' vs 'Panorama actual'.
        """
        if block not in self.data:
            return None

        # 1. Búsqueda exacta
        if topic_input in self.data[block]:
            return topic_input

        # 2. Búsqueda por similitud de texto (limpiando números)
        def clean(s):
            return re.sub(r"^\d+[\.\-\s]+", "", s).strip().lower()

        target_clean = clean(topic_input)

        best_match = None
        highest_ratio = 0

        for key in self.data[block].keys():
            if key == "summary":
                continue
            key_clean = clean(key)

            # Si coinciden exactamente tras limpiar
            if key_clean == target_clean:
                return key

            # Si son muy parecidos (ej: >90%)
            # Si no tienes fuzzywuzzy, usa 'in' simple
            if target_clean in key_clean or key_clean in target_clean:
                return key

        return None

    def get_topic_data(self, block: str, topic: str) -> Dict:
        real_key = self.find_topic_key(block, topic)
        if real_key:
            return self.data[block][real_key]
        return {}

    def is_topic_fully_complete(self, block: str, topic: str) -> bool:
        data = self.get_topic_data(block, topic)
        if not data:
            return False

        text_ok = data.get("status_text") == "done"
        images = data.get("images", [])

        # Si tiene imágenes definidas, todas deben estar 'done'
        if images:
            images_ok = all(img.get("status") == "done" for img in images)
            return text_ok and images_ok

        return text_ok

    def update_text_status(
        self, block: str, topic: str, md_path: str, images_data: List[Dict[str, str]]
    ):
        """
        Registra el texto generado.
        images_data espera una lista de dicts: [{'prompt': '...', 'title': '...'}, ...]
        """
        real_key = self.find_topic_key(block, topic) or topic

        if block not in self.data:
            self.data[block] = {}
        if real_key not in self.data[block]:
            self.data[block][real_key] = {}

        # 1. Recuperamos las imágenes que ya existían
        existing_images = self.data[block][real_key].get("images", [])

        new_images = []
        for img_req in images_data:
            # Buscamos si este prompt exacto ya estaba
            found = next(
                (
                    img
                    for img in existing_images
                    if img.get("prompt") == img_req["prompt"]
                ),
                None,
            )

            if found:
                # Actualizamos el título por si ha mejorado, pero mantenemos estado y archivo
                found["title"] = img_req.get("title", "Figura")
                new_images.append(found)
            else:
                # Es nuevo
                new_images.append(
                    {
                        "prompt": img_req["prompt"],
                        "title": img_req.get(
                            "title", "Figura"
                        ),  # <--- GUARDAMOS EL TÍTULO
                        "status": "pending",
                        "file": None,
                    }
                )

        self.data[block][real_key].update(
            {"status_text": "done", "md_file": str(md_path), "images": new_images}
        )
        self._save()

    def update_image_status(
        self, block: str, topic: str, prompt_index: int, file_path: str
    ):
        real_key = self.find_topic_key(block, topic)
        if not real_key:
            # Si no encuentra la clave (raro), intenta usar el topic tal cual
            real_key = topic

        try:
            if block in self.data and real_key in self.data[block]:
                self.data[block][real_key]["images"][prompt_index]["status"] = "done"
                self.data[block][real_key]["images"][prompt_index]["file"] = str(
                    file_path
                )
                self._save()
        except Exception as e:
            print(f"⚠️ Error actualizando tracker imagen: {e}")

    def is_audio_complete(self, block: str, topic: str) -> bool:
        """Comprueba si el tema ya tiene su audio generado."""
        topic_data = self.get_topic_data(block, topic)
        audio_data = topic_data.get("audio", {})

        # Consideramos completo si tiene tanto el guion como el fichero de audio
        return bool(audio_data.get("script_file") and audio_data.get("audio_file"))

    def update_audio_status(
        self, block: str, topic: str, script_path: str = None, audio_path: str = None
    ):
        """Registra las rutas del guion y del audio generado en el YAML, permitiendo progreso parcial."""
        real_key = self.find_topic_key(block, topic) or topic

        if block not in self.data:
            self.data[block] = {}
        if real_key not in self.data[block]:
            self.data[block][real_key] = {}

        # Recuperamos los datos actuales por si ya había algo guardado
        current_audio_data = self.data[block][real_key].get("audio", {})

        # Mantenemos lo que ya existía si no nos pasan un valor nuevo
        final_script = (
            script_path if script_path else current_audio_data.get("script_file")
        )
        final_audio = audio_path if audio_path else current_audio_data.get("audio_file")

        # El estado solo será 'done' si tenemos ambos archivos
        status = "done" if (final_script and final_audio) else "partial"

        self.data[block][real_key]["audio"] = {
            "status": status,
            "script_file": str(final_script) if final_script else None,
            "audio_file": str(final_audio) if final_audio else None,
        }
        self._save()


# Instancia global
tracker = ProgressTracker()
