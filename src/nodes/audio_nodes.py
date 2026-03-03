import os
import wave  # Para construir el archivo WAV (Opción Gemini)
import asyncio  # <--- NUEVO IMPORT: Para Edge TTS
import edge_tts  # <--- NUEVO IMPORT: Para Edge TTS
from gtts import gTTS
from langchain_core.prompts import ChatPromptTemplate
from utils.config import get_gemini_text_model, get_gemini_audio_client
from utils.state import AudioGraphState
from utils.file_manager import get_audio_paths
from utils.prompt_loader import load_prompt
from langchain_core.output_parsers import StrOutputParser
from utils.tracker import tracker

# Importación necesaria para el config de audio nativo (Opción Gemini)
from google.genai import types


def generate_script_node(state: AudioGraphState):
    """Nodo 1: Transforma el Markdown crudo en un guion de podcast."""
    print(f"--- 🎙️ Redactando guion de Masterclass para: {state['current_topic']} ---")

    # 1. Preparar las rutas
    script_path, audio_path = get_audio_paths(
        state["current_block"], state["topic_index"], state["current_topic"]
    )

    # Si por algún motivo ya existe el guion, lo leemos y nos saltamos la generación
    if script_path.exists():
        with open(script_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            # COMPROBACIÓN: Que no sea un archivo vacío
            if content:
                print(f"   ⏭️  El guion ya existe: {script_path.name}")
                return {"masterclass_script": content}
            else:
                print(f"   ⚠️ El guion existe pero está vacío. Regenerando...")

    # 2. Invocar al LLM
    llm = get_gemini_text_model()
    system_prompt = load_prompt("masterclass_prompt.txt")

    # --- CAMBIO AQUÍ: Pasamos los datos como mensaje Human ---
    human_template = """
Redacta la clase magistral basándote en el siguiente contenido.

TEXTO DEL TEMA:
{source_text}

DESCRIPCIONES VISUALES DISPONIBLES (Úsalas para enriquecer tus explicaciones):
{image_descriptions}
    """

    prompt = ChatPromptTemplate.from_messages(
        [("system", system_prompt), ("human", human_template)]
    )
    # ---------------------------------------------------------

    chain = prompt | llm | StrOutputParser()

    print("   -> Generando adaptación a lenguaje hablado...")
    script_content = chain.invoke(
        {
            "source_text": state["source_text"],
            "image_descriptions": state["image_descriptions"],
        }
    )

    # 3. Guardar el guion en texto
    with open(script_path, "w", encoding="utf-8") as f:
        f.write(script_content)

    print(f"   ✅ Guion guardado en: {script_path.name}")

    # --- GUARDADO PARCIAL INMEDIATO ---
    tracker.update_audio_status(
        state["current_block"], state["current_topic"], script_path=str(script_path)
    )
    # -----------------------------------------

    return {"masterclass_script": script_content}


def generate_audio_node(state: AudioGraphState):
    """Nodo 2: Toma el guion y genera el archivo de audio con el motor seleccionado."""
    print(f"--- 🎧 Grabando audio para: {state['current_topic']} ---")

    script_path, audio_path = get_audio_paths(
        state["current_block"], state["topic_index"], state["current_topic"]
    )

    if audio_path.exists():
        print(f"   ⏭️  El audio ya existe: {audio_path.name}")
        return {"audio_file_path": str(audio_path)}

    script_text = state.get("masterclass_script", "")

    if not script_text:
        print("   ❌ Error: No hay guion para generar el audio.")
        return {"audio_file_path": ""}

    # ==========================================
    # OPCIÓN 1: Edge TTS (ACTIVA - Gratis, voz española, sin límites)
    # ==========================================
    print("   -> Sintetizando voz con Edge TTS (Voz: Álvaro - es-ES)...")
    try:
        VOICE = "es-ES-AlvaroNeural"  # Voz de catedrático español

        async def _generate_audio():
            communicate = edge_tts.Communicate(script_text, VOICE)
            await communicate.save(str(audio_path))

        asyncio.run(_generate_audio())

        if audio_path.exists() and audio_path.stat().st_size > 0:
            print(f"   ✅ Audio PRO guardado en: {audio_path.name}")
            return {"audio_file_path": str(audio_path)}
        else:
            print(
                "   ❌ Error: El proceso terminó pero el archivo de audio está vacío."
            )
            return {"audio_file_path": ""}

    except Exception as e:
        print(f"   ❌ Error generando audio con Edge TTS: {e}")
        return {"audio_file_path": ""}

    # ==========================================
    # OPCIÓN 2: Gemini Native Audio (COMENTADA)
    # ==========================================
    """
    print("   -> Sintetizando voz con Gemini 2.5 Flash Native Audio...")
    try:
        # Obtenemos el cliente con la API KEY gratuita
        client = get_gemini_audio_client()

        # Leemos el modelo desde el entorno, con un valor por defecto si no lo encuentras
        model_name = os.getenv(
            "GEMINI_AUDIO_MODEL", "gemini-2.5-flash-native-audio-preview-12-2025"
        )

        # --- INYECTAMOS LAS NOTAS DEL DIRECTOR ---
        director_notes = (
            "INSTRUCCIONES DE LOCUCIÓN: Actúa como un locutor profesional. "
            "Lee el siguiente guion estrictamente con acento de España (castellano peninsular puro). "
            "Tu tono debe ser el de un catedrático de universidad: solemne, grave, pausado, didáctico y con autoridad. "
            "No leas estas instrucciones en voz alta, comienza directamente con el guion:\\n\\n"
        )

        audio_prompt = director_notes + script_text

        # Llamada a la API usando el nuevo SDK
        response = client.models.generate_content(
            model=model_name,
            contents=audio_prompt,
            config=types.GenerateContentConfig(
                response_modalities=["AUDIO"],
                # --- APLICAMOS LA VOZ DE CHARON ---
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name="Charon"
                        )
                    )
                ),
            ),
        )

        # Extraemos los bytes de audio de la respuesta
        audio_bytes = None
        for part in response.candidates[0].content.parts:
            if part.inline_data and part.inline_data.mime_type.startswith("audio/"):
                audio_bytes = part.inline_data.data
                break

        if audio_bytes:
            # --- Construimos la cabecera del WAV ---
            with wave.open(str(audio_path), "wb") as wav_file:
                wav_file.setnchannels(1)  # 1 Canal (Mono)
                wav_file.setsampwidth(2)  # 16 bits (2 bytes por muestra)
                wav_file.setframerate(24000)  # Tasa de muestreo de Gemini: 24kHz
                wav_file.writeframes(audio_bytes)
            
            print(f"   ✅ Audio PRO guardado en: {audio_path.name}")
            return {"audio_file_path": str(audio_path)}
        else:
            print("   ❌ Error: Gemini no devolvió datos de audio en la respuesta.")
            return {"audio_file_path": ""}

    except Exception as e:
        print(f"   ❌ Error generando audio con Gemini: {e}")
        return {"audio_file_path": ""}
    """

    # ==========================================
    # OPCIÓN 3: gTTS (Local y básica) - COMENTADA
    # ==========================================
    """
    from gtts import gTTS
    try:
        print("   -> Sintetizando voz con gTTS (Fallback)...")
        tts = gTTS(text=script_text, lang='es', tld='es', slow=False)
        tts.save(str(audio_path))
        print(f"   ✅ Audio gTTS guardado en: {audio_path.name}")
        return {"audio_file_path": str(audio_path)}
    except Exception as e:
        print(f"   ❌ Error generando audio con gTTS: {e}")
        return {"audio_file_path": ""}
    """
