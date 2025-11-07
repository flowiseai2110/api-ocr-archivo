import google.generativeai as genai

# Configura tu API key
API_KEY = "AIzaSyAYmv2vKjLuLg8ZG_WBMyFSnOjtp8GVSbM"  # Reemplaza con tu clave real
genai.configure(api_key=API_KEY)

# Configurar modelo Gemini Flash 2.0
model = genai.GenerativeModel('gemini-2.0-flash-exp')

print("=" * 50)
print("✅ VALIDADOR DE DOCUMENTOS PRONABEC")
print("=" * 50)
print("\n🔧 Sistema configurado correctamente")
print("📄 Listo para validar documentos\n")

# Prueba simple de conexión
try:
    response = model.generate_content("Di solo: 'Sistema funcionando correctamente ✅'")
    print(response.text)
except Exception as e:
    print(f"❌ Error: {e}")