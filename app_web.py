import os
import json
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

# 1. Cargamos tu clave secreta
load_dotenv()

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY")
)

# 2. El molde de datos estricto de nuestro negocio
class LeadComercial(BaseModel):
    nombre: str = Field(description="Nombre de la persona que escribe el correo")
    empresa: str | None = Field(default=None, description="Nombre de la empresa si se menciona, o None")
    email: str = Field(description="Correo electrónico que aparece en el texto")
    telefono: str | None = Field(default=None, description="Número de teléfono de contacto si aparece")
    urgencia: str = Field(description="Clasifica la urgencia estrictamente como: Alta, Media o Baja")
    presupuesto_estimado: str = Field(description="Presupuesto mencionado, o 'No especificado'")
    resumen_necesidad: str = Field(description="Resumen en máximo 15 palabras del servicio que buscan")

# 3. DISEÑO DE LA INTERFAZ WEB (Streamlit)
st.set_page_config(page_title="Extractor de Leads B2B", page_icon="⚡", layout="wide")

st.title("⚡ Cualificador Automático de Leads con IA")
st.write("Herramienta interna para transformar correos caóticos de clientes en datos estructurados al instante.")

# Caja de texto interactiva para que el usuario pegue el correo
email_input = st.text_area(
    "Bandeja de entrada (Pega aquí el mensaje del cliente):", 
    height=150, 
    placeholder="Ejemplo: Hola, soy Marta de la clínica X, necesitamos un sistema..."
)

# Botón principal de acción
if st.button("🔍 Extraer y Clasificar Datos", type="primary"):
    if not email_input.strip():
        st.warning("⚠️ Por favor, pega algún texto antes de analizar.")
    else:
        with st.spinner("La Inteligencia Artificial está analizando el mensaje..."):
            # Llamamos a la API de Groq
            respuesta = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {
                        "role": "system",
                        "content": f"Eres un analista de datos B2B. Extrae la información del correo y devuélvela ESTRICTAMENTE en un objeto JSON válido que siga este esquema:\n{LeadComercial.model_json_schema()}"
                    },
                    {
                        "role": "user",
                        "content": f"Extrae los datos de este correo comercial:\n\n{email_input}"
                    }
                ],
                response_format={"type": "json_object"},
                temperature=0
            )
            
            # Convertimos el JSON de texto a un diccionario de Python para diseñar la pantalla
            datos = json.loads(respuesta.choices[0].message.content)
            
            st.success("¡Datos extraídos y clasificados con éxito!")
            
            # Mostramos las métricas clave en 3 columnas visuales
            col1, col2, col3 = st.columns(3)
            col1.metric("🚨 Nivel de Urgencia", datos.get("urgencia", "N/A"))
            col2.metric("💰 Presupuesto Estimado", datos.get("presupuesto_estimado", "N/A"))
            col3.metric("📞 Teléfono de Contacto", str(datos.get("telefono", "No indicado")))
            
            st.divider()
            
            # Mostramos la ficha completa y el JSON limpio listo para exportar
            col_izq, col_der = st.columns([1, 1])
            with col_izq:
                st.subheader("📌 Resumen de Necesidad")
                st.info(datos.get("resumen_necesidad", "Sin resumen"))
                st.write(f"**Nombre:** {datos.get('nombre')}")
                st.write(f"**Empresa:** {datos.get('empresa')}")
                st.write(f"**Email:** {datos.get('email')}")
            
            with col_der:
                st.subheader("📦 Objeto JSON (Para Base de Datos)")
                st.json(datos)