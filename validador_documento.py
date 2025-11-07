import google.generativeai as genai
from pathlib import Path

# Configura tu API key
API_KEY = "AIzaSyAYmv2vKjLuLg8ZG_WBMyFSnOjtp8GVSbM"  # Reemplaza con tu clave
genai.configure(api_key=API_KEY)

# Configurar modelo
model = genai.GenerativeModel('gemini-2.0-flash-exp')

def validar_documento(ruta_imagen, datos_sistema, criterios):
    """
    Valida un documento contra criterios específicos de PRONABEC
    Soporta PDFs de múltiples páginas
    """
    
    # Cargar el archivo
    archivo_path = Path(ruta_imagen)
    
    # Crear el prompt con los criterios
    prompt = f"""
Eres un validador de documentos para PRONABEC (Programa Nacional de Becas - Perú).

⚠️ IMPORTANTE: El documento puede tener MÚLTIPLES PÁGINAS. Lee TODAS las páginas del documento antes de validar.

DATOS DEL POSTULANTE EN EL SISTEMA:
{datos_sistema}

CRITERIOS DE VALIDACIÓN:
{criterios}

INSTRUCCIONES:
1. Lee TODAS las páginas del documento adjunto
2. Extrae todos los datos relevantes de TODAS las páginas (ejemplo: cara frontal Y posterior del DNI)
3. Compara los datos extraídos con los datos del sistema
4. Valida cada criterio especificado
5. Detecta cualquier inconsistencia, error o problema

FORMATO DE RESPUESTA (JSON):
{{
    "total_paginas_leidas": número,
    "documento_legible": true/false,
    "datos_extraidos": {{
        "pagina_1": {{}},
        "pagina_2": {{}},
        "etc": {{}}
    }},
    "validaciones": [
        {{
            "criterio": "nombre del criterio",
            "resultado": "APROBADO/RECHAZADO/REQUIERE_REVISION",
            "confianza": 0.95,
            "detalle": "explicación detallada",
            "pagina_fuente": número
        }}
    ],
    "inconsistencias_detectadas": [],
    "decision_final": "APROBADO/RECHAZADO/REQUIERE_REVISION_HUMANA",
    "razon_decision": "explicación"
}}
"""
    
    try:
        print(f"📤 Subiendo documento: {archivo_path.name}")
        
        # Subir el archivo a Gemini (soporta PDFs multipágina automáticamente)
        archivo = genai.upload_file(ruta_imagen)
        
        print(f"✅ Archivo subido correctamente")
        print(f"⏳ Analizando todas las páginas del documento...")
        
        # Generar respuesta - Gemini lee automáticamente todas las páginas
        response = model.generate_content([prompt, archivo])
        
        print(f"✅ Análisis completado\n")
        
        return response.text
        
    except Exception as e:
        return f"❌ Error al procesar documento: {e}"

# Ejemplo de uso
if __name__ == "__main__":
    print("=" * 60)
    print("🎓 VALIDADOR DE DOCUMENTOS PRONABEC")
    print("=" * 60)
    
    # Datos de ejemplo (simula lo que viene de tu sistema)
    datos_sistema = """
    - Nombre: DIEGO ARMANDO JESUS LUNA QUINTO
    - DNI: 44836469
    - Fecha de nacimiento: 21/10/1987
    - Fecha de postulación: 10/10/2024
    """
    
    # Criterios de validación
    criterios = """
    1. El número de DNI debe coincidir exactamente con el registrado
    2. El nombre debe coincidir (permitir variaciones menores en orden)
    3. La fecha de emisión del DNI debe ser anterior a la fecha de postulación
    4. El documento debe estar legible y sin alteraciones visibles
    5. La foto del DNI debe corresponder a un documento oficial peruano
    """
    
    # Ruta del documento a validar
    print("\n📄 Esperando documento para validar...")
    print("💡 Coloca un documento (DNI, certificado, etc.) en la carpeta del proyecto")
    print("   y escribe el nombre del archivo (ej: dni_prueba.jpg)\n")
    
    nombre_archivo = input("Nombre del archivo: ")
    
    if Path(nombre_archivo).exists():
        print(f"\n⏳ Validando documento: {nombre_archivo}...")
        print("-" * 60)
        
        resultado = validar_documento(
            ruta_imagen=nombre_archivo,
            datos_sistema=datos_sistema,
            criterios=criterios
        )
        
        print("\n📋 RESULTADO DE LA VALIDACIÓN:")
        print("=" * 60)
        print(resultado)
        print("=" * 60)
    else:
        print(f"\n❌ Error: No se encontró el archivo '{nombre_archivo}'")
        print("   Asegúrate de que esté en la carpeta del proyecto")