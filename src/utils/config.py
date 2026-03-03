import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from google import genai
from google.genai import types

load_dotenv()


# --- CLASE WRAPPER PARA IMÁGENES ---
class GoogleImageModel:
    """
    Clase que unifica la generación de imágenes, ya sea usando
    modelos 'Imagen' (difusión) o 'Gemini' (multimodal).
    """

    def __init__(self, api_key: str, model_name: str):
        self.client = genai.Client(api_key=api_key)
        self.model_name = model_name

    def generate(self, prompt: str) -> bytes:
        """Devuelve los bytes de la imagen o None si falla."""
        try:
            # LÓGICA A: Familia IMAGEN (3.0, etc.)
            if "imagen" in self.model_name.lower():
                print(f"      ⚙️ [Config] Motor Imagen: {self.model_name}")
                response = self.client.models.generate_images(
                    model=self.model_name,
                    prompt=prompt,
                    config=types.GenerateImagesConfig(
                        number_of_images=1,
                        aspect_ratio="1:1",
                        include_rai_reason=True,
                        output_mime_type="image/png",
                    ),
                )
                if response.generated_images:
                    return response.generated_images[0].image.image_bytes

            # LÓGICA B: Familia GEMINI (2.0 Flash, Pro, etc.)
            else:
                print(f"      ⚙️ [Config] Motor Gemini: {self.model_name}")
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=[prompt],
                    config=types.GenerateContentConfig(
                        response_modalities=["IMAGE"],
                        safety_settings=[
                            {
                                "category": "HARM_CATEGORY_HARASSMENT",
                                "threshold": "BLOCK_ONLY_HIGH",
                            },
                            {
                                "category": "HARM_CATEGORY_HATE_SPEECH",
                                "threshold": "BLOCK_ONLY_HIGH",
                            },
                            {
                                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                                "threshold": "BLOCK_ONLY_HIGH",
                            },
                            {
                                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                                "threshold": "BLOCK_ONLY_HIGH",
                            },
                        ],
                    ),
                )
                if response.candidates and response.candidates[0].content.parts:
                    for part in response.candidates[0].content.parts:
                        if part.inline_data:
                            return part.inline_data.data

            return None

        except Exception as e:
            print(f"      ❌ Error en GoogleImageModel ({self.model_name}): {e}")
            # Si es error de API Key/Modelo, lo lanzamos para verlo claro
            if "API key not valid" in str(e) or "400" in str(e):
                raise e
            return None


# --- FUNCIONES DE CARGA ---


def get_gemini_text_model():
    """Retorna el modelo LangChain para texto."""
    api_key = os.getenv("GOOGLE_API_KEY")
    # Usa un modelo seguro por defecto si falla la variable
    model_name = os.getenv("GOOGLE_TEXT_MODEL", "gemini-2.0-flash")

    if not api_key:
        raise ValueError("❌ CRÍTICO: GOOGLE_API_KEY no encontrada.")

    return ChatGoogleGenerativeAI(
        model=model_name,
        temperature=0.3,
        google_api_key=api_key,
        # CORRECCIÓN: Formato Dict {Categoría: Umbral} para LangChain
        safety_settings={
            "HARM_CATEGORY_HARASSMENT": "BLOCK_ONLY_HIGH",
            "HARM_CATEGORY_HATE_SPEECH": "BLOCK_ONLY_HIGH",
            "HARM_CATEGORY_SEXUALLY_EXPLICIT": "BLOCK_ONLY_HIGH",
            "HARM_CATEGORY_DANGEROUS_CONTENT": "BLOCK_ONLY_HIGH",
        },
    )


def get_google_image_model():
    """Retorna nuestra clase personalizada GoogleImageModel."""
    api_key = os.getenv("GOOGLE_API_KEY")
    # Usa un modelo seguro por defecto
    model_name = os.getenv("GOOGLE_IMAGE_MODEL", "gemini-2.5-flash-image")

    if not api_key:
        raise ValueError("❌ CRÍTICO: GOOGLE_API_KEY no encontrada.")

    return GoogleImageModel(api_key, model_name)


def get_gemini_audio_client():
    """
    Devuelve el cliente nativo del nuevo SDK de Google para generación de audio.
    Utiliza una clave de API secundaria (gratuita) para separar las cuotas.
    """
    api_key_free = os.getenv("GOOGLE_API_KEY_FREE")
    if not api_key_free:
        raise ValueError("❌ Falta la variable GOOGLE_API_KEY_FREE en el archivo .env")

    # En el nuevo SDK instanciamos un Cliente directamente
    client = genai.Client(api_key=api_key_free)

    return client
