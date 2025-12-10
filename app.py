import os
from google import genai
from google.genai import types
from PyPDF2 import PdfReader 
from dotenv import load_dotenv # Importación clave para cargar .env

# ----------------------------------------------------------------------
# ⬇️ 1. CARGAR VARIABLES DE ENTORNO 
# ----------------------------------------------------------------------
load_dotenv() 

# --- 2. CONFIGURACIÓN DE LA API DE GEMINI ---
try:
    # genai.Client() automáticamente buscará la clave en la variable 
    # de entorno 'GEMINI_API_KEY' (cargada por load_dotenv)
    client = genai.Client() 
    model = 'gemini-2.5-flash' 
except Exception as e:
    # Verificación si la clave está ausente o hay otro error de inicialización
    if os.getenv("GEMINI_API_KEY") is None:
        print("Error: La clave 'GEMINI_API_KEY' no se encontró.")
        print("Asegúrate de que el archivo .env existe en la misma carpeta y contiene la clave.")
    else:
        print(f"Error al inicializar el cliente de Gemini: {e}")
        
    exit()

# ----------------------------------------------------------------------
# --- 3. FUNCIÓN PARA EXTRAER TEXTO DEL PDF ---
# ----------------------------------------------------------------------
def extraer_texto_de_pdf(ruta_pdf):
    """Extrae todo el texto de un archivo PDF."""
    texto = ""
    try:
        with open(ruta_pdf, 'rb') as archivo:
            lector = PdfReader(archivo)
            for pagina in lector.pages:
                texto += pagina.extract_text() or ""
        return texto
    except FileNotFoundError:
        print(f"Error: Archivo no encontrado en la ruta {ruta_pdf}")
        return None
    except Exception as e:
        print(f"Error al leer el PDF: {e}")
        return None

# ----------------------------------------------------------------------
# --- 4. FUNCIÓN PARA GENERAR PREGUNTAS CON GEMINI ---
# ----------------------------------------------------------------------
def generar_preguntas(contenido_pdf, numero_preguntas=5):
    """Llama a la API de Gemini para generar preguntas basadas en el contenido."""
    
    # Instrucciones detalladas para el modelo (Prompt Engineering)
    prompt = f"""
    Eres un experto en evaluación de contenidos. Tu tarea es generar exactamente {numero_preguntas} preguntas de opción múltiple (con 4 opciones cada una) sobre el siguiente texto.
    
    El formato de salida **debe ser una lista numerada** y seguir estrictamente este patrón para cada pregunta:
    
    1. [La pregunta]
    A) [Opción 1]
    B) [Opción 2, la correcta]
    C) [Opción 3]
    D) [Opción 4]
    
    Incluye la respuesta correcta al final de la pregunta, encerrada entre corchetes, por ejemplo: [Respuesta Correcta: B)].
    
    --- CONTENIDO DEL PDF ---
    {contenido_pdf}
    """
    
    print("Generando preguntas con el modelo Gemini...")
    try:
        response = client.models.generate_content(
            model=model,
            contents=[prompt],
            config=types.GenerateContentConfig(
                temperature=0.7 # Un poco de creatividad para buenas preguntas
            )
        )
        return response.text
    except Exception as e:
        return f"Error al generar contenido con la API de Gemini: {e}"

# ----------------------------------------------------------------------
# --- 5. FUNCIÓN PRINCIPAL DE LA APP ---
# ----------------------------------------------------------------------
def main():
    print("🚀 Iniciando generador de cuestionarios con Gemini API")
    
    # ⚠️ CAMBIA ESTA RUTA por la ubicación de tu archivo PDF de prueba
    ruta_del_pdf = 'documento_de_prueba.pdf' 
    
    # 1. Extraer el texto
    contenido = extraer_texto_de_pdf(ruta_del_pdf)
    
    if contenido and len(contenido.strip()) > 100: # Mínimo de texto
        # 2. Generar las 5 preguntas
        preguntas_generadas = generar_preguntas(contenido, numero_preguntas=5)
        
        print("\n--- ✅ PREGUNTAS GENERADAS ---")
        print(preguntas_generadas)
        print("---------------------------------")
        
    elif contenido:
        print("El contenido extraído del PDF es demasiado corto o está vacío. Asegúrate de que el PDF contenga texto legible.")
    else:
        print("No se pudo proceder con la generación de preguntas.")


if __name__ == "__main__":
    main()