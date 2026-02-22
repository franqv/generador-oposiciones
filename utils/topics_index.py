# utils/topics_index.py


def roman_to_int(roman: str) -> int:
    """Ayuda a convertir 'Bloque IV' en '04' para los nombres de archivo."""
    roman_map = {
        "I": 1,
        "II": 2,
        "III": 3,
        "IV": 4,
        "V": 5,
        "VI": 6,
        "VII": 7,
        "VIII": 8,
        "IX": 9,
    }
    return roman_map.get(roman.replace("Bloque ", "").split(":")[0].strip(), 0)


# Diccionario maestro: { "Nombre Bloque": [ "Tema 1...", "Tema 2..." ] }
OPOSICIONES_INDEX = {
    # "Bloque I: Fundamentos y Programación": [
    #     "1. Panorama actual de la Ciencia de Datos y sus aplicaciones en la investigación.",
    #     "2. Modelado de problemas científicos.",
    #     "3. Programación estructurada y programación orientada a objetos.",
    #     "4. Programación en Python para ciencia de datos.",
    #     "5. Desarrollo de software abierto y metodologías ágiles.",
    #     "6. Programación en entornos HPC (high performance computing, paralelización).",
    # ],
    # "Bloque II: Matemáticas y Estadística Numérica": [
    #     "7. Incertidumbre y errores en el análisis de datos: diferencias entre incertidumbre estadística y sistemática, tipos de errores y propagación.",
    #     "8. Definición y propiedades de variables aleatorias.",
    #     "9. Funciones de densidad y de distribución de probabilidad.",
    #     "10. Medidas descriptivas: media, mediana, varianza, percentiles.",
    #     "11. Estimación puntual y por intervalos de confianza.",
    #     "12. Pruebas de hipótesis: t-student, chi-cuadrado, ANOVA.",
    #     "13. Integración numérica: métodos básicos (rectángulo, trapecio, Simpson) y avanzados (cuadraturas de Gauss, métodos adaptativos).",
    #     "14. Resolución numérica de ecuaciones diferenciales ordinarias (ODE).",
    #     "15. Métodos de Euler, Runge-Kutta y sistemas rígidos.",
    #     "16. Ecuaciones en derivadas parciales (PDE) y esquemas de discretización.",
    #     "17. Aplicaciones numéricas en simulaciones físicas y químicas.",
    # ],
    # "Bloque III: Inteligencia Artificial y Machine Learning": [
    #     "18. Fundamentos del aprendizaje supervisado y no supervisado.",
    #     "19. Regresiones lineales y logísticas para predicción.",
    #     "20. Algoritmos de clasificación: KNN, SVM, árboles de decisión.",
    #     "21. Redes neuronales artificiales: arquitectura, retropropagación y redes convolucionales (CNN).",
    #     "22. Aprendizaje profundo con frameworks como TensorFlow y PyTorch.",
    # ],
    # "Bloque IV: Algoritmia Avanzada y Grafos": [
    #     "23. Estructuras y recorridos en grafos: BFS, DFS, caminos mínimos.",
    #     "24. Algoritmos de grafos aplicados a redes y bioinformática.",
    #     "25. Resolución de problemas combinatorios: backtracking y programación dinámica.",
    #     "26. Aritmética de precisión y cómputo de grandes enteros.",
    #     "27. Transformada rápida de Fourier y análisis de señales.",
    #     "28. Simulaciones estocásticas con el método de Monte Carlo.",
    # ],
    # "Bloque V: Agentes y Sistemas Complejos": [
    #     "29. Sistemas multiagente: fundamentos, arquitecturas y tipos de agentes (reactivos, deliberativos e híbridos).",
    #     "30. Protocolos de comunicación y negociación entre agentes.",
    #     "31. Aplicaciones en simulación social, robótica y logística.",
    #     "32. Plataformas de desarrollo de agentes: JADE, MASON.",
    #     "33. Modelado basado en agentes para sistemas complejos.",
    # ],
    # "Bloque VI: Tipología de Datos (Temporal, Espacial, Texto, Imagen)": [
    #     "34. Modelado y predicción con series temporales: ARIMA, SARIMA.",
    #     "35. Tratamiento de datos espaciales con GIS y análisis de patrones.",
    #     "36. Procesamiento de imágenes: filtros, detección de bordes, segmentación.",
    #     "37. Análisis de texto: tokenización, extracción de tópicos, NLP.",
    #     "38. Clasificación de documentos y sentimiento con aprendizaje automático.",
    #     "39. Fusión de datos heterogéneos y multidimensionales.",
    # ],
    # "Bloque VII: Gestión del Dato, Semántica y Open Science": [
    #     "40. Fundamentos de la Web Semántica y datos enlazados (Linked Data).",
    #     "41. Ontologías y esquemas RDF para modelado de conocimiento.",
    #     "42. Vocabularios, estándares abiertos y metadatos estructurados en repositorios científicos.",
    #     "43. Herramientas para datos conectados: SPARQL, Protégé.",
    #     "44. Interoperabilidad semántica en contextos científicos.",
    #     "45. Principios del acceso abierto (Open Access, Open Data).",
    #     "46. Licencias de datos: CC BY, CC0 y uso legal de datasets.",
    #     "47. Protocolos de acceso a datos abiertos: OAI-PMH, REST.",
    #     "48. Plataformas y portales de datos abiertos científicos.",
    #     "49. Servicios web para visualización e interacción con datos.",
    #     "50. Integración de APIs abiertas en aplicaciones científicas.",
    #     "51. Procesos de ingestión y normalización de datos crudos.",
    #     "52. Formatos abiertos y estructurados para preservación a largo plazo.",
    #     "53. Repositorios digitales: institucionales y temáticos, estrategias de versionado y documentación de datasets.",
    #     "54. Planes de gestión de datos (DMP) en proyectos de investigación.",
    #     "55. Certificación y estándares para preservación digital (OAIS, ISO 16363).",
    # ],
    # "Bloque VIII: Aplicaciones Sectoriales": [
    #     "56. Aplicaciones en bioinformática: análisis genómico y proteómico.",
    #     "57. Modelado climático y simulación ambiental.",
    #     "58. Predicción de fallos y mantenimiento predictivo en ingeniería.",
    #     "59. Modelado estadístico de datos económicos y sociales.",
    #     "60. Análisis de datos en astrofísica y ciencias espaciales.",
    # ],
    "Bloque IX: Temario Complementario (Legislación, Gestión y Específicos A1/A2)": [
        "61. La Constitución Española de 1978: Derechos y deberes fundamentales. Políticas de igualdad de género y contra la violencia de género.",
        "62. Marco Administrativo: Ley 39/2015 (Procedimiento Administrativo Común) y Ley 40/2015 (Régimen Jurídico del Sector Público).",
        "63. Marco Normativo de la I+D+i: Ley 14/2011 de la Ciencia, la Tecnología y la Innovación (y sus modificaciones).",
        "64. El Sistema Español de Ciencia, Tecnología e Innovación (SECTI) y el Plan Estatal de Investigación Científica y Técnica.",
        "65. Programas Europeos: El Programa Marco de la Unión Europea (Horizonte Europa) y gestión de proyectos internacionales.",
        "66. Organización Institucional: Los Organismos Públicos de Investigación (OPIs). Estructura, naturaleza y funciones del CSIC.",
        "67. Diseño Asistido por Ordenador (CAD): Fundamentos y aplicaciones en el ámbito de la investigación (Tema específico de Técnicos Superiores).",
        "68. Prevención de Riesgos Laborales aplicable a entornos de investigación, centros de cálculo y laboratorios.",
    ]
}
