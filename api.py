from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
import google.generativeai as genai
from pathlib import Path
import json
import os
from datetime import datetime

# Configuración
API_KEY = "AIzaSyAYmv2vKjLuLg8ZG_WBMyFSnOjtp8GVSbM"  # Tu clave
genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash-lite')

# Crear la aplicación FastAPI
app = FastAPI(
    title="ValidaPe API",
    description="API de validación de documentos para entidades peruanas",
    version="1.0.0"
)

# Carpeta temporal para archivos
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.get("/")
def root():
    """Endpoint raíz - información de la API"""
    return {
        "nombre": "ValidaPe API",
        "version": "1.0.0",
        "estado": "activo",
        "documentacion": "/docs",
        "descripcion": "API de validación de documentos con IA"
    }

@app.get("/health")
def health_check():
    """Verifica que la API esté funcionando"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "gemini_configured": API_KEY != "TU_API_KEY_AQUI"
    }

@app.post("/api/v1/validate")
async def validate_document(
    file: UploadFile = File(..., description="Documento a validar (PDF, JPG, PNG)"),
    datos_sistema: str = Form(..., description="Datos del postulante en formato JSON"),
    criterios: str = Form(..., description="Criterios de validación en formato JSON")
):
    """
    Valida un documento contra criterios específicos
    
    - **file**: Documento a validar (PDF, imagen)
    - **datos_sistema**: JSON con datos del postulante
    - **criterios**: JSON con criterios de validación
    """
    
    try:
        # Validar extensión del archivo
        allowed_extensions = [".pdf", ".jpg", ".jpeg", ".png"]
        file_extension = Path(file.filename).suffix.lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"Formato no soportado. Use: {', '.join(allowed_extensions)}"
            )
        
        # Guardar archivo temporalmente
        file_path = UPLOAD_DIR / f"{datetime.now().timestamp()}_{file.filename}"
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Prompt OPTIMIZADO (más corto y rápido)
        prompt = f"""Valida documento. Lee TODAS las páginas.

DATOS SISTEMA:
{datos_sistema}

CRITERIOS:
{criterios}

Responde JSON (sin markdown):
{{"documento_legible": true/false, "tipo_documento": "", "datos_extraidos": {{}}, "validaciones": [{{"criterio":"", "resultado":"APROBADO/RECHAZADO/REVISAR", "confianza":0.95, "detalle":""}}], "inconsistencias": [], "decision_final":"APROBADO/RECHAZADO/REVISAR", "razon":""}}"""
        
        # Subir archivo a Gemini y procesar
        uploaded_file = genai.upload_file(str(file_path))
        response = model.generate_content([prompt, uploaded_file])
        
        # Limpiar respuesta (remover markdown si existe)
        resultado_texto = response.text.strip()
        if resultado_texto.startswith("```json"):
            resultado_texto = resultado_texto.replace("```json", "").replace("```", "").strip()
        if resultado_texto.endswith("```"):
            resultado_texto = resultado_texto[:-3].strip()
        
        # Convertir a JSON
        try:
            resultado = json.loads(resultado_texto)
        except json.JSONDecodeError:
            # Si no es JSON válido, devolver como texto
            resultado = {
                "raw_response": resultado_texto,
                "warning": "La respuesta no pudo ser parseada como JSON"
            }
        
        # Eliminar archivo temporal
        file_path.unlink()
        
        # Agregar metadata
        resultado["metadata"] = {
            "archivo_original": file.filename,
            "tamano_bytes": len(content),
            "timestamp_procesamiento": datetime.now().isoformat()
        }
        
        return JSONResponse(content=resultado)
        
    except Exception as e:
        # Limpiar archivo si existe
        if 'file_path' in locals() and file_path.exists():
            file_path.unlink()
        
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar documento: {str(e)}"
        )

@app.post("/api/v1/validate-batch")
async def validate_batch():
    """Endpoint para validación en lote (próximamente)"""
    return {
        "status": "coming_soon",
        "message": "La validación en lote estará disponible próximamente"
    }

if __name__ == "__main__":
    import uvicorn
    print("=" * 60)
    print("🚀 Iniciando ValidaPe API")
    print("=" * 60)
    print("\n📡 Documentación interactiva: http://localhost:8000/docs")
    print("📋 Documentación alternativa: http://localhost:8000/redoc")
    print("\n⏳ Presiona Ctrl+C para detener\n")
    
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)