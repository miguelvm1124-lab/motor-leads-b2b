import os
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field

# 1. Cargamos tu clave secreta del archivo .env
load_dotenv()

# 2. Conectamos con el servidor ultra rápido de Groq
client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY")
)

# 3. EL MOLDE DE DATOS: Obligamos a la IA a responder exactamente en esta estructura
class LeadComercial(BaseModel):
    nombre: str = Field(description="Nombre de la persona que escribe el correo")
    empresa: str | None = Field(default=None, description="Nombre de la empresa si se menciona, o None")
    email: str = Field(description="Correo electrónico que aparece en el texto")
    telefono: str | None = Field(default=None, description="Número de teléfono de contacto si aparece")
    urgencia: str = Field(description="Clasifica la urgencia estrictamente como: Alta, Media o Baja")
    presupuesto_estimado: str = Field(description="Presupuesto mencionado, o 'No especificado'")
    resumen_necesidad: str = Field(description="Resumen en máximo 15 palabras del servicio que buscan")

# 4. El correo caótico que recibiría un negocio
email_cliente = """
Hola buenos dias!! soy Carlos de la empresa Reformas Integrales Madrid, mira es que he visto vuestra web 
y me urge muchísimo montar un sistema para responder automáticamente a los clientes que nos escriben por WhatsApp 
porque estamos perdiendo ventas por tardar en contestar. Tenemos un presupuesto para esto de unos 1500 euros más o menos 
pero necesitamos tenerlo andando la semana que viene como muy tarde porque abrimos campaña. 
Por favor llamame al 654987321 hoy mismo o escríbeme a carlos.reformas@gmail.com. Un saludo gracias!!
"""

print("Procesando correo desestructurado con IA...\n")

# 5. Llamamos a la API usando el formato json_object (universal y sin errores 400)
respuesta = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {
            "role": "system",
            "content": f"Eres un analista de datos B2B. Extrae la información del correo y devuélvela ESTRICTAMENTE en un objeto JSON válido que siga este esquema:\n{LeadComercial.model_json_schema()}"
        },
        {
            "role": "user",
            "content": f"Extrae los datos de este correo comercial:\n\n{email_cliente}"
        }
    ],
    response_format={"type": "json_object"},
    temperature=0
)

# 6. Imprimimos el resultado limpio
print("--- DATOS EXTRAÍDOS (LISTOS PARA GUARDAR) ---")
print(respuesta.choices[0].message.content)