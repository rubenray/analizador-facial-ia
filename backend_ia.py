from datetime import datetime
import os
import urllib.request
import tempfile
import cv2
from fpdf import FPDF
from google import genai
from google.genai import types
import numpy as np
from PIL import Image, ImageDraw
from pydantic import BaseModel, Field

##
def obtener_ruta_cascade() -> str:
    # 1. Intentar ruta nativa de OpenCV si existe
    if hasattr(cv2, "data") and hasattr(cv2.data, "haarcascades"):
        ruta_nativa = os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml")
        if os.path.exists(ruta_nativa):
            return ruta_nativa

    # 2. Respaldo: descargar el XML oficial si no está en el entorno
    ruta_local = "haarcascade_frontalface_default.xml"
    if not os.path.exists(ruta_local):
        url = "https://githubusercontent.com"
        urllib.request.urlretrieve(url, ruta_local)
    return ruta_local

def validar_imagen_opencv(pil_image: Image.Image) -> tuple[bool, str]:
    img_rgb = np.array(pil_image.convert("RGB"))
    gray = cv2.cvtColor(cv2.cvtColor(img_rgb, cv2.COLOR_RGB2BGR), cv2.COLOR_BGR2GRAY)
    
    face_cascade = cv2.CascadeClassifier(obtener_ruta_cascade())
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(100, 100))
    
    if len(faces) == 0:
        return False, "No se detectó un rostro frontal claro. Acércate y mira de frente."
    if len(faces) > 1:
        return False, "Se detectó más de un rostro. Asegúrate de salir solo tú en la foto."
        
    x, y, w, h = faces[0]
    rostro_gray = gray[y : y + h, x : x + w]
    brillo = np.mean(rostro_gray)
    if brillo < 65:
        return False, f"Imagen muy oscura ({brillo:.0f}/255). Busca mejor luz frontal."
    if brillo > 220:
        return False, f"Imagen sobreexpuesta ({brillo:.0f}/255). Evita luz directa fuerte."
    if cv2.Laplacian(rostro_gray, cv2.CV_64F).var() < 35:
        return False, "La foto salió borrosa o movida. Mantén firme la cámara."
        
    return True, "Calidad de imagen óptima para análisis."






######



class HallazgoVisual(BaseModel):
    zona: str = Field(description="Ej. Frente, mejilla izquierda, zona T, contorno ocular")
    condicion: str = Field(description="Ej. Poros dilatados, hiperpigmentación, líneas finas")
    severidad: str = Field(description="Leve, Moderada o Alta")
    box_2d: list[int] = Field(description="Coordenadas [ymin, xmin, ymax, xmax] normalizadas de 0 a 1000.")


class DiagnosticoVisual(BaseModel):
    tipo_piel_estimado: str
    hallazgos: list[HallazgoVisual]
    observaciones_visuales: str


class PlanTratamiento(BaseModel):
    tratamiento_principal: str
    tratamiento_complementario: str
    justificacion_clinica: str
    sesiones_sugeridas: str
    cuidados_post_tratamiento: str


class ReporteRedaccion(BaseModel):
    saludo_personalizado: str
    resumen_ejecutivo: str
    recomendacion_estilo_vida: str


def anotar_imagen_hallazgos(imagen: Image.Image, hallazgos: list[HallazgoVisual]) -> Image.Image:
    img_anotada = imagen.convert("RGB").copy()
    draw = ImageDraw.Draw(img_anotada, "RGBA")
    ancho, alto = img_anotada.size
    grosor = max(2, int(min(ancho, alto) * 0.006))
    colores = {"Leve": (46, 204, 113, 255), "Moderada": (243, 156, 18, 255), "Alta": (231, 76, 60, 255)}

    for idx, h in enumerate(hallazgos, start=1):
        if len(h.box_2d) != 4:
            continue
        ymin, xmin, ymax, xmax = h.box_2d
        x1, y1 = max(0, int((xmin / 1000.0) * ancho)), max(0, int((ymin / 1000.0) * alto))
        x2, y2 = min(ancho, int((xmax / 1000.0) * ancho)), min(alto, int((ymax / 1000.0) * alto))
        color_borde = colores.get(h.severidad.capitalize(), (52, 152, 219, 255))
        draw.rectangle([x1, y1, x2, y2], fill=(color_borde[0], color_borde[1], color_borde[2], 35), outline=color_borde, width=grosor)
        tam_badge = max(22, int(min(ancho, alto) * 0.045))
        y_badge = max(0, y1 - tam_badge)
        draw.rectangle([x1, y_badge, x1 + int(tam_badge * 1.3), y_badge + tam_badge], fill=color_borde)
        draw.text((x1 + int(tam_badge * 0.25), y_badge + int(tam_badge * 0.2)), f"#{idx}", fill=(255, 255, 255, 255))
    return img_anotada


def ejecutar_agentes(api_key: str, imagen: Image.Image, nombre: str, edad: int, contras: list[str]):
    client = genai.Client(api_key=api_key)

    p1 = (
        "Especialista en cosmiatría. Evalúa textura, poros dilatados, brillo sebáceo, manchas, rojeces, "
        "cicatrices, líneas de expresión y flacidez. Devuelve 'box_2d' [ymin, xmin, ymax, xmax] de 0 a 1000. En español."
    )
    r1 = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[imagen, p1],
        config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=DiagnosticoVisual, temperature=0.2),
    )
    diag = DiagnosticoVisual.model_validate_json(r1.text)

    catalogo = "HydraFacial, Plasma Rico en Plaquetas (PRP), Hollywood Peel, Dermapen, Luz Pulsada Intensa (IPL), Radiofrecuencia Facial, Radiofrecuencia Fraccionada, Ultrasonido Facial"
    p2 = (
        f"Médico estético. Paciente {edad} años. Contraindicaciones: {', '.join(contras) or 'Ninguna'}. "
        f"Diagnóstico: {diag.model_dump_json()}. Elige EXCLUSIVAMENTE de: {catalogo}. "
        "Si hay embarazo/marcapasos evita Radiofrecuencia y Ultrasonido HIFU. Si hay piel irritada/isotretinoína prioriza HydraFacial."
    )
    r2 = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=p2,
        config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=PlanTratamiento, temperature=0.3),
    )
    plan = PlanTratamiento.model_validate_json(r2.text)

    p3 = f"Redacta informe estético empático y claro en español para {nombre}. Diagnóstico: {diag.model_dump_json()}. Plan: {plan.model_dump_json()}."
    r3 = client.models.generate_content(
        model="gemini-3.5-flash",
        contents=p3,
        config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=ReporteRedaccion, temperature=0.4),
    )
    red = ReporteRedaccion.model_validate_json(r3.text)
    return diag, plan, red
