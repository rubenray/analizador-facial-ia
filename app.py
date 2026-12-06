#AQ.Ab8RN6KSTdJqf4hmzqTV5_QpLx9Uar5YCCA7LnvnqlezNJEdtw

# ==========================================
# CONFIGURACIÓN DE MARCA (EDITA AQUÍ)
# ==========================================
RUTA_LOGO = "logo.png"  # Guarda tu imagen en la misma carpeta del proyecto
TITULO_EMPRESA = "Mio TEMPO Dra. Laura Raygosa"
SUBTITULO_EMPRESA = "Especialistas en Medicina Estetica y Cuidado Facial"
TEXTO_ADICIONAL = (
    "Aqui puedes escribir tus datos de contacto, direccion, horarios, "
    "promociones vigentes o el texto legal que definiras mas adelante."
)





from datetime import datetime
import os
import tempfile
from backend_ia import (
    DiagnosticoVisual,
    PlanTratamiento,
    ReporteRedaccion,
    anotar_imagen_hallazgos,
    ejecutar_agentes,
    validar_imagen_opencv,
)
from fpdf import FPDF
from PIL import Image
import streamlit as st

#st.set_page_config(page_title="Analizador Facial IA", layout="centered")

col_logo, col_tit = st.columns([1, 4])
with col_logo:
    if os.path.exists(RUTA_LOGO):
        st.image(RUTA_LOGO, use_column_width=True)
with col_tit:
    st.title(TITULO_EMPRESA)
    st.caption(SUBTITULO_EMPRESA)

st.info(TEXTO_ADICIONAL)



#api_key = os.environ.get("GEMINI_API_KEY") or st.sidebar.text_input("Ingresa tu GEMINI_API_KEY", type="password")
##api_key = "AQ.Ab8RN6KQkJvrPVweBqgNTpTtELEqUnS7Vbzp2hTLkcwLUXDASw"
api_key = st.secrets.get("GEMINI_API_KEY", os.environ.get("GEMINI_API_KEY", ""))

######
class ReportePDF(FPDF):
    def header(self):
        # Logotipo a la izquierda
        if os.path.exists(RUTA_LOGO):
            self.image(RUTA_LOGO, x=10, y=8, w=26)

        # Título de la empresa
        self.set_xy(40, 10)
        self.set_font("Helvetica", "B", 15)
        self.set_text_color(30, 60, 90)
        self.cell(0, 7, limpiar_txt(TITULO_EMPRESA), align="L", ln=True)

        # Subtítulo
        self.set_x(40)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(70, 130, 150)
        self.cell(0, 5, limpiar_txt(SUBTITULO_EMPRESA), align="L", ln=True)

        # Texto adicional configurable (se ajusta automáticamente si ocupa varias líneas)
        self.set_x(40)
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(90, 90, 90)
        self.multi_cell(158, 4.2, limpiar_txt(TEXTO_ADICIONAL), align="L")

        # Fecha de evaluación
        self.set_x(40)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, f"Fecha de evaluacion: {datetime.now().strftime('%d/%m/%Y %H:%M')}", align="L", ln=True)

        # Línea separadora dinámica (baja según el alto del logo o del texto)
        y_linea = max(self.get_y() + 3, 38)
        self.set_y(y_linea)
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-18)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.multi_cell(
            0,
            4,
            limpiar_txt(f"{TITULO_EMPRESA} - Reporte orientativo generado por IA. No sustituye valoracion medica presencial."),
            align="C",
        )




   ##########
class ReportePDF(FPDF):
    def header(self):
        # Logotipo a la izquierda
        if os.path.exists(RUTA_LOGO):
            self.image(RUTA_LOGO, x=10, y=8, w=26)

        # Título de la empresa
        self.set_xy(40, 10)
        self.set_font("Helvetica", "B", 15)
        self.set_text_color(30, 60, 90)
        self.cell(0, 7, limpiar_txt(TITULO_EMPRESA), align="L", ln=True)

        # Subtítulo
        self.set_x(40)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(70, 130, 150)
        self.cell(0, 5, limpiar_txt(SUBTITULO_EMPRESA), align="L", ln=True)

        # Texto adicional configurable (se ajusta automáticamente si ocupa varias líneas)
        self.set_x(40)
        self.set_font("Helvetica", "", 8.5)
        self.set_text_color(90, 90, 90)
        self.multi_cell(158, 4.2, limpiar_txt(TEXTO_ADICIONAL), align="L")

        # Fecha de evaluación
        self.set_x(40)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 5, f"Fecha de evaluacion: {datetime.now().strftime('%d/%m/%Y %H:%M')}", align="L", ln=True)

        # Línea separadora dinámica (baja según el alto del logo o del texto)
        y_linea = max(self.get_y() + 3, 38)
        self.set_y(y_linea)
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-18)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(120, 120, 120)
        self.multi_cell(
            0,
            4,
            limpiar_txt(f"{TITULO_EMPRESA} - Reporte orientativo generado por IA. No sustituye valoracion medica presencial."),
            align="C",
        )






##########



def limpiar_txt(texto: str) -> str:
    return texto.encode("latin-1", "replace").decode("latin-1")


def generar_pdf_bytes(nombre: str, edad: int, img_anotada: Image.Image, diag: DiagnosticoVisual, plan: PlanTratamiento, red: ReporteRedaccion) -> bytes:
    pdf = ReportePDF()
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=22)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        img_anotada.convert("RGB").save(tmp.name, format="JPEG", quality=88)
        tmp_path = tmp.name
    try:
        y_ini = pdf.get_y()
        pdf.image(tmp_path, x=12, y=y_ini, w=54)
        pdf.set_xy(72, y_ini)
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, limpiar_txt(f"Paciente: {nombre} | Edad: {edad}"), ln=True)
        #pdf.cell(0, 7, limpiar_txt(f"Paciente: {nombre} ({edad} anos)"), ln=True)
        pdf.set_x(72)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(40, 100, 130)
        pdf.cell(0, 7, limpiar_txt(f"Tipo de piel: {diag.tipo_piel_estimado}"), ln=True)
        pdf.set_x(72)
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(50, 50, 50)
        pdf.multi_cell(126, 5, limpiar_txt(f"{red.saludo_personalizado}\n{red.resumen_ejecutivo}"))
        pdf.set_xy(12, y_ini + 58)
        pdf.set_font("Helvetica", "I", 7.5)
        pdf.cell(54, 4, "Verde: Leve | Naranja: Mod. | Rojo: Alta", align="C")
        pdf.set_y(max(pdf.get_y() + 8, y_ini + 66))

        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(30, 60, 90)
        pdf.cell(0, 8, "1. Hallazgos Detectados por Zona", ln=True)
        pdf.set_fill_color(230, 240, 248)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(55, 7, "ID / Zona", border=1, fill=True)
        pdf.cell(95, 7, "Condicion", border=1, fill=True)
        pdf.cell(40, 7, "Severidad", border=1, fill=True, ln=True)
        pdf.set_font("Helvetica", "", 9.5)
        for idx, h in enumerate(diag.hallazgos, start=1):
            pdf.cell(55, 7, limpiar_txt(f"#{idx} - {h.zona}"), border=1)
            pdf.cell(95, 7, limpiar_txt(h.condicion), border=1)
            pdf.cell(40, 7, limpiar_txt(h.severidad), border=1, ln=True)
        pdf.ln(6)

        pdf.set_font("Helvetica", "B", 11)
        pdf.set_text_color(30, 60, 90)
        pdf.cell(0, 8, "2. Protocolo Sugerido", ln=True)
        pdf.set_fill_color(245, 248, 250)
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(20, 90, 50)
        pdf.cell(0, 7, limpiar_txt(f"Principal: {plan.tratamiento_principal}"), border="LTR", fill=True, ln=True)
        pdf.set_font("Helvetica", "B", 9.5)
        pdf.set_text_color(40, 80, 120)
        pdf.cell(0, 7, limpiar_txt(f"Complementario: {plan.tratamiento_complementario}"), border="LR", fill=True, ln=True)
        pdf.set_font("Helvetica", "", 9.5)
        pdf.set_text_color(40, 40, 40)
        detalle = f"Sesiones: {plan.sesiones_sugeridas}\nJustificacion: {plan.justificacion_clinica}\nCuidados: {plan.cuidados_post_tratamiento}\nEstilo de vida: {red.recomendacion_estilo_vida}"
        pdf.multi_cell(0, 5.5, limpiar_txt(detalle), border="LBR", fill=True)
        return bytes(pdf.output())
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


st.title("Analizador Facial Estético con IA")
with st.expander("1. Datos del Paciente", expanded=True):
    c1, c2 = st.columns([2, 1])
    nombre = c1.text_input("Nombre completo", value="Paciente Demo")
    edad = c2.number_input("Edad", min_value=18, max_value=90, value=35)
    col_a, col_b = st.columns(2)
    emb = col_a.checkbox("Embarazo o lactancia")
    marc = col_a.checkbox("Marcapasos o implantes metálicos")
    iso = col_b.checkbox("Isotretinoína (últimos 6 meses)")
    sens = col_b.checkbox("Irritación o lesión activa")
    contras = [t for cond, t in [(emb, "Embarazo"), (marc, "Marcapasos"), (iso, "Isotretinoína"), (sens, "Piel irritada")] if cond]

st.subheader("2. Captura Fotográfica")
metodo = st.radio("Entrada:", ["Cámara Web", "Subir Foto"], horizontal=True)
foto = st.camera_input("Toma foto frontal") if metodo == "Cámara Web" else st.file_uploader("Sube JPG/PNG", type=["jpg", "jpeg", "png"])

if foto is not None:
    if not api_key:
        st.error("Configura tu GEMINI_API_KEY en la barra lateral o entorno.")
        st.stop()
    img_pil = Image.open(foto)
    valida, msg_cv = validar_imagen_opencv(img_pil)
    if not valida:
        st.error(msg_cv)
        st.stop()
    st.success(msg_cv)

    if st.button("Iniciar Análisis", type="primary"):
        with st.spinner("Ejecutando agentes de IA y generando reporte..."):
            diag, plan, red = ejecutar_agentes(api_key, img_pil, nombre, edad, contras)
            img_marcada = anotar_imagen_hallazgos(img_pil, diag.hallazgos)
            pdf_bytes = generar_pdf_bytes(nombre, edad, img_marcada, diag, plan, red)

        col_i, col_r = st.columns([1, 1.3])
        col_i.image(img_marcada, caption="Verde: Leve | Naranja: Mod. | Rojo: Alta", use_column_width=True)
        col_r.write(f"**Tipo de piel:** {diag.tipo_piel_estimado}")
        col_r.write(diag.observaciones_visuales)
        st.table([{"ID": f"#{i}", "Zona": h.zona, "Condición": h.condicion, "Severidad": h.severidad} for i, h in enumerate(diag.hallazgos, 1)])
        st.success(f"**Principal:** {plan.tratamiento_principal}")
        st.info(f"**Complementario:** {plan.tratamiento_complementario}")
        st.write(f"**Justificación:** {plan.justificacion_clinica}")
        st.download_button("Descargar Reporte PDF", data=pdf_bytes, file_name=f"Reporte_{nombre.replace(' ', '_')}.pdf", mime="application/pdf", type="primary")
