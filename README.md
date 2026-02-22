# 📚 Generador Automático de Temarios (Oposiciones)

Este proyecto es una herramienta avanzada basada en Inteligencia Artificial diseñada para generar de forma autónoma, estructurada y visual temarios completos para oposiciones. 

Utiliza la potencia de los modelos de Gemini (texto e imagen) orquestados mediante **LangGraph**, permitiendo generar el contenido en texto Markdown, inyectar conceptos clave, crear diagramas explicativos y generar resúmenes globales por bloques.

---

## 🏗️ Arquitectura del Sistema

El sistema utiliza una **Arquitectura de Grafos Padre-Hijo (Subgrafos)** para mantener el código limpio, escalable y tolerante a fallos.

### 1. Grafo Orquestador (Padre)
Es el "cerebro" general de la aplicación. Se encarga de leer el índice del temario, gestionar las colas de bloques y temas, recuperar el historial si el programa se pausó, y decidir cuándo llamar al generador de temas o al generador de resúmenes.

![Diagrama del Orquestador](documentation/diagrama_orquestador.png)

* **`init_orchestrator`**: Carga el índice y la configuración.
* **`prepare_next_block`**: Prepara la cola de temas para un bloque específico.
* **`process_topic`**: Delega la generación de un tema concreto al *Grafo Generador* (Hijo) o recupera los datos de `progress.yaml` si ya estaba hecho.
* **`process_block_summary`**: Al terminar un bloque, compila el historial de texto e imágenes y genera un resumen global y un mapa mental.

### 2. Grafo Generador (Hijo)
Es el "obrero" especializado. Recibe un único tema, lo procesa y devuelve los resultados al orquestador.

![Diagrama del Generador](documentation/diagrama_generador.png)

* **`topic_node`**: Genera el contenido Markdown del tema, extrae conceptos clave y propone prompts para generar imágenes explicativas.
* **`image_node`**: Toma los prompts visuales y genera las imágenes (PNG) guardándolas en disco y registrando las referencias (Ej: *Ref 5.1: Ciclo de Vida*).

---

## ✨ Características Principales

* **Persistencia Inteligente (`progress.yaml`)**: El sistema guarda el progreso en tiempo real. Si la ejecución se detiene por un error de red o límite de cuota, al volver a arrancar leerá el tracker y **saltará los temas ya generados**, ahorrando tiempo y costes de API.
* **Manejo Seguro de Archivos**: Sanitización automática de títulos para evitar errores del sistema operativo (caracteres ilegales, rutas largas).
* **Referencias Cruzadas**: Las imágenes generadas se catalogan y se pasan al nodo de resumen, permitiendo al LLM hacer referencias cruzadas perfectas en el texto final (ej. *"Como se observa en la Referencia 3.2..."*).
* **Resúmenes Opcionales**: Controlable mediante variables de entorno.

---

## 🚀 Configuración y Uso

### 1. Variables de Entorno (`.env`)
Asegúrate de configurar tus preferencias en un archivo `.env` en la raíz del proyecto:

```env
# Configuración del flujo
# true = Genera el resumen y el mapa mental al acabar el bloque
# false = Se salta el resumen (ideal para pruebas rápidas)
GENERATE_BLOCK_SUMMARY=true
```

### 2. Definición del Temario
El índice de temas debe definirse en `utils/topics_index.py` bajo el diccionario `OPOSICIONES_INDEX`.

### 3. Ejecución
Para lanzar la generación del temario, simplemente ejecuta el orquestador principal:

```bash
python main.py
```

## 📁 Estructura de Salida
Los archivos generados se organizan automáticamente de forma limpia:

```text
output/
├── Bloque01/
│   ├── Tema 01. Panorama actual.md
│   ├── Tema 02. Modelado de problemas.md
│   ├── Resumen_BloqueI.md
│   └── img/
│       ├── T01_1.png
│       ├── T01_2.png
│       └── B01_Map_1.png
```