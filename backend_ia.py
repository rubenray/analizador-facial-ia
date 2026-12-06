import cv2
from google import genai
from google.genai import types
import numpy as np
from PIL import Image, ImageDraw
from pydantic import BaseModel, Field


def validar_imagen_opencv(pil_image: Image.Image) -> tuple[bool, str]:
    """Valida resolución mínima, iluminación y nitidez sin depender de HaarCascades."""
    img_rgb = np.array(pil_image.convert("RGB"))
    alto, ancho, _ = img_rgb.shape

    if ancho < 200 or alto < 200:
        return False, "La imagen tiene muy baja resolución. Toma una foto más cerca."

    gray = cv2.cvtColor(img_rgb, cv2.COLOR_RGB2GRAY)

    # Analizar la región central (60% central donde debe ubicarse el rostro)
    y1, y2 = int(alto * 0.2), int(alto * 0.8)
    x1, x2 = int(ancho * 0.2), int(ancho * 0.8)
    zona_central = gray[y1:y2, x1:x2]

    # 1. Validar iluminación
    brillo = float(np.mean(zona_central))
    if brillo < 55:
        return False, f"Imagen muy oscura ({brillo:.0f}/255). Busca mejor iluminación frontal."
    if brillo > 225:
        return False, f"Imagen sobreexpuesta ({brillo:.0f}/255). Evita luz directa fuerte."

    # 2. Validar nitidez (varianza del Laplaciano)
    nitidez = float(cv2.Laplacian(zona_central, cv2.CV_64F).var())
    if nitidez < 30:
        return False, "La foto salió borrosa o movida. Mantén firme la cámara al capturar."

    return True, "Calidad de imagen óptima para análisis."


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





####
from google.genai.errors import APIError
import streamlit as st

def ejecutar_agentes(api_key: str, imagen: Image.Image, nombre: str, edad: int, contras: list[str]):
    # Limpiar posibles espacios accidentales en la clave
    client = genai.Client(api_key=api_key.strip())
    modelo = "gemini-3.5-flash-lite"

    # Redimensionar copia para evitar payload pesado (mantiene proporciones para box_2d)
    img_envio = imagen.convert("RGB").copy()
    img_envio.thumbnail((1024, 1024))

    try:
        p1 = (
            "Especialista en cosmiatría. Evalúa textura, poros dilatados, brillo sebáceo, manchas, rojeces, "
            "cicatrices, líneas de expresión y flacidez. Devuelve 'box_2d' [ymin, xmin, ymax, xmax] de 0 a 1000. En español."
        )
        r1 = client.models.generate_content(
            model=modelo,
            contents=[img_envio, p1],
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
            model=modelo,
            contents=p2,
            config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=PlanTratamiento, temperature=0.3),
        )
        plan = PlanTratamiento.model_validate_json(r2.text)

        p3 = f"Redacta informe estético empático y claro en español para {nombre}. Diagnóstico: {diag.model_dump_json()}. Plan: {plan.model_dump_json()}."
        r3 = client.models.generate_content(
            model=modelo,
            contents=p3,
            config=types.GenerateContentConfig(response_mime_type="application/json", response_schema=ReporteRedaccion, temperature=0.4),
        )
        red = ReporteRedaccion.model_validate_json(r3.text)
        return diag, plan, red

    except APIError as e:
        st.error(f"Detalle de Google Gemini API ({e.code}): {e.message}")
        st.stop()

####


