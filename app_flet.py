import os
import flet as ft
from google import genai 
from PyPDF2 import PdfReader
from dotenv import load_dotenv

# -------------------------------------------------------------
# CONFIGURAR GEMINI
# -------------------------------------------------------------
load_dotenv()

try:
    client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))
    MODEL = "gemini-2.5-flash"
except Exception as e:
    print("Error iniciando Gemini:", e)
    client = None
    MODEL = None
print("API KEY LEÍDA:", os.getenv("GOOGLE_API_KEY"))


def extraer_texto_de_pdf(ruta):
    """Extrae texto de un archivo PDF dado su ruta."""
    try:
        lector = PdfReader(ruta)
        contenido = ""
        # Itera sobre todas las páginas para extraer el texto
        for pagina in lector.pages:
            contenido += pagina.extract_text() or ""
        return contenido
    except:
        return None


def generar_preguntas(texto, n=5):
    """Genera n preguntas de opción múltiple usando la API de Gemini."""
    if client is None:
        return "Error: Gemini no está inicializado (revisa tu GEMINI_API_KEY)."

    prompt = f"""
    Crea {n} preguntas de opción múltiple basadas en este contenido. La respuesta debe ser SOLO el cuestionario.

    Contenido:
    ---
    {texto}
    ---

    Formato estrictamente requerido para cada pregunta:
    1. Pregunta
    A) Opción A
    B) Opción B
    C) Opción C
    D) Opción D
    [Respuesta Correcta: X]
    """

    try:
        # Llamada a la API de Gemini
        response = client.models.generate_content(
            model=MODEL,
            contents=[
                {"role": "user", "parts": [
                    {"text": "Eres un generador experto y estricto de preguntas de examen."},
                    {"text": prompt}
                ]}
            ],
            config={
                "temperature": 0.7,
            }
        )
        # La respuesta de Gemini se accede a través de .text
        return response.text
    except Exception as e:
        return f"Error generando preguntas con Gemini: {e}"


# -------------------------------------------------------------
# INTERFAZ FLET (Sin Cambios)
# -------------------------------------------------------------
def main(page: ft.Page):
    page.title = "Generador de Preguntas desde PDF (Gemini)"
    page.window_width = 800
    page.window_height = 700

    status = ft.Text("Listo.")
    result_area = ft.Column(scroll=ft.ScrollMode.ADAPTIVE, expand=True)
    progress = ft.ProgressRing(visible=False)

    def on_pick(e: ft.FilePickerResultEvent):
        if not e.files:
            return

        pdf = e.files[0]
        ruta = pdf.path  

        status.value = f"Leyendo PDF: {pdf.name}"
        progress.visible = True
        page.update()

        contenido = extraer_texto_de_pdf(ruta)

        if not contenido or len(contenido.strip()) < 50:
            result_area.controls = [ft.Text("No se pudo leer texto del PDF o es muy corto.", color="red")]
            progress.visible = False
            status.value = "Error ❌"
            page.update()
            return

        status.value = "Generando preguntas con Gemini..."
        page.update()

        preguntas = generar_preguntas(contenido)

        result_area.controls = [ft.Text(preguntas, selectable=True)]
        status.value = "Completado ✔"
        progress.visible = False
        page.update()

    file_picker = ft.FilePicker(on_result=on_pick)
    page.overlay.append(file_picker)

    page.add(
        ft.Column(
            [
                ft.Text("🧠 Generador de Cuestionarios (Gemini)", size=24, weight="bold"),
                ft.Row(
                    [
                        ft.FilledButton(
                            "📤 Seleccionar PDF",
                            icon="upload_file",
                            on_click=lambda _: file_picker.pick_files(
                                allow_multiple=False,
                                allowed_extensions=["pdf"]
                            )
                        ),
                        progress,
                        status
                    ]
                ),
                ft.Divider(),
                ft.Text("Resultado:", size=20, weight="bold"),
                result_area,
            ],
            expand=True,
            spacing=20,
        )
    )


if __name__ == "__main__":
    ft.app(target=main)