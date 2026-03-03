# 📚 Generador de Temarios y Audiolibros de Oposiciones con IA

> **Transforma un índice de temas en una Academia Digital completa.**
> Genera temarios detallados en Markdown con diagramas, guiones de podcast adaptados pedagógicamente y **audiolibros completos** narrados por voces neuronales de alta calidad (Castellano), todo de forma automática.

## 🚀 Características

- **Redacción Académica:** Utiliza **Google Gemini** para investigar y redactar temas completos, rigurosos y estructurados (Markdown).
- **Ilustraciones Técnicas:** Genera descripciones visuales y diagramas para enriquecer los apuntes.
- **Profesor Virtual:** Convierte el temario técnico en una "Masterclass" hablada, con tono solemne, didáctico y cercano.
- **Narración Neuronal (Edge TTS):** Genera audio ilimitado y gratuito usando la voz `es-ES-AlvaroNeural` (Microsoft Azure), con acento de España y calidad de estudio.
- **Resiliencia Total:** Sistema de guardado parcial mediante `progress.yaml`. Si la generación se corta, puedes retomarla exactamente donde se quedó.
- **Audiolibro Final (.m4b):** Script automático que une todos los temas, añade metadatos y crea un archivo de audiolibro con capítulos navegables.

## 🛠️ Requisitos Previos

1. **Python 3.10+**
2. **Poetry** (Gestor de dependencias):
   ```bash
   pip install poetry
   ```
3. **FFmpeg** (Necesario para compilar el audiolibro):
   - **Windows:** `winget install --id Gyan.FFmpeg -e` (Reiniciar terminal tras instalar).
   - **Mac:** `brew install ffmpeg`
   - **Linux:** `sudo apt install ffmpeg`

## 📦 Instalación

1. Clona el repositorio y entra en la carpeta:
   ```bash
   git clone [https://github.com/tu-usuario/generador-oposiciones.git](https://github.com/tu-usuario/generador-oposiciones.git)
   cd generador-oposiciones
   ```

2. Instala las dependencias con Poetry:
   ```bash
   poetry install
   ```

3. Configura tus credenciales:
   - Crea un archivo `.env` en la raíz (puedes usar `example.env` como base).
   - Pega tu `GOOGLE_API_KEY`.

## ▶️ Uso

El proyecto está estructurado en scripts ejecutables situados en la carpeta `scripts/`. Debes ejecutarlos desde la raíz del proyecto usando `poetry run`.

### 1. Generar Temarios y Audios (El Orquestador)
Este es el script principal. Lee el índice de temas, comprueba qué falta en `progress.yaml` y genera el contenido pendiente.

```bash
poetry run python scripts/main.py
```
* **Salida Texto:** `output/BloqueX/` (Archivos `.md` e imágenes).
* **Salida Audio:** `output_audios/BloqueX/` (Archivos `.txt` guion y `.mp3` audio).

### 2. Sincronizar Estado (Mantenimiento)
Si has borrado archivos manualmente o el `progress.yaml` se ha desincronizado, ejecuta este script. Escaneará tu disco duro y actualizará la base de datos de progreso automáticamente.

```bash
poetry run python scripts/sync_tracker.py
```

### 3. Crear el Audiolibro Final 🎧
Cuando tengas varios temas generados (o el temario completo), este script unirá todos los MP3 en un único archivo `.m4b` con capítulos.

```bash
poetry run python scripts/generar_audiolibro.py
```
* **Salida:** Un archivo `Temario_Audiolibro.m4b` en la raíz del proyecto, listo para escuchar en tu móvil.

## 📂 Estructura del Proyecto

```text
.
├── src/                    # Código fuente (Librería interna)
│   ├── graphs/             # Lógica de LangGraph (Orquestador)
│   ├── nodes/              # Nodos de generación (Texto, Audio, Imágenes)
│   └── utils/              # Herramientas (Config, Archivos, Tracker)
│
├── scripts/                # Scripts ejecutables
│   ├── main.py             # Punto de entrada principal
│   ├── sync_tracker.py     # Reparador de estado
│   └── generar_audiolibro.py # Compilador FFmpeg (.mp3 a .m4b)
│
├── output/                 # 📄 SALIDA DE TEXTO (Temarios .md e Imágenes)
├── output_audios/          # 🎧 SALIDA DE AUDIO (Guiones .txt y Audios .mp3)
├── progress.yaml           # 💾 BASE DE DATOS DE ESTADO (No borrar)
├── masterclass_prompt.txt  # Prompt del sistema (Personalidad del profesor)
├── pyproject.toml          # Configuración de dependencias
├── .env                    # Variables de entorno (API Keys)
└── README.md               # Documentación
```

## 🤖 Tecnologías

- **LangChain & LangGraph:** Orquestación de flujos de IA.
- **Google Gemini API:** Generación de contenido multimodal (Texto e Imágenes).
- **Edge TTS:** Síntesis de voz neuronal gratuita.
- **FFmpeg:** Procesamiento de audio digital.

## 📝 Licencia

Este proyecto es de uso personal y educativo.
Autor: Francisco Quintana Velasco