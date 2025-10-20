"""
Script para probar el detector de IA con imágenes de ejemplo
"""
import requests
import json
import os
from pathlib import Path

# URL de la API
BASE_URL = "http://127.0.0.1:5000"

def test_image(image_path, description):
    """Prueba una imagen y muestra los resultados"""
    print(f"\n{'='*80}")
    print(f"Probando: {description}")
    print(f"Archivo: {image_path}")
    print('='*80)
    
    if not os.path.exists(image_path):
        print(f"❌ ERROR: No se encontró la imagen {image_path}")
        return
    
    try:
        with open(image_path, 'rb') as f:
            files = {'file': (os.path.basename(image_path), f, 'image/jpeg')}
            response = requests.post(f"{BASE_URL}/analyze", files=files)
        
        if response.status_code == 200:
            result = response.json()
            
            # Mostrar veredicto
            verdict = "🤖 GENERADA CON IA" if result.get('is_ai_generated') else "📸 IMAGEN REAL"
            confidence = result.get('confidence', 0) * 100
            
            print(f"\n{verdict}")
            print(f"Confianza: {confidence:.1f}%")
            
            # Mostrar información de la imagen
            if 'image_info' in result:
                info = result['image_info']
                print(f"\nResolución: {info['width']} x {info['height']} px")
                print(f"Formato: {info['format']}")
                print(f"Modo: {info['mode']}")
            
            # Mostrar scoring
            if 'debug' in result:
                debug = result['debug']
                print(f"\nScoring:")
                print(f"  Puntuación IA: {debug['ai_score']}")
                print(f"  Puntuación Real: {debug['real_score']}")
            
            # Mostrar indicadores
            if 'indicators' in result and result['indicators']:
                print(f"\nIndicadores encontrados:")
                for indicator in result['indicators']:
                    print(f"  {indicator}")
            
            return result
        else:
            print(f"❌ Error en la solicitud: {response.status_code}")
            print(response.text)
            
    except requests.exceptions.ConnectionError:
        print("❌ ERROR: No se puede conectar al servidor Flask")
        print("Asegúrate de que la aplicación esté corriendo en http://127.0.0.1:5000")
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")

def main():
    print("\n" + "="*80)
    print("🔍 PRUEBA DEL DETECTOR DE IMÁGENES IA")
    print("="*80)
    
    # Verificar que el servidor esté corriendo
    try:
        response = requests.get(BASE_URL)
        if response.status_code != 200:
            print("⚠️  ADVERTENCIA: El servidor puede no estar corriendo correctamente")
    except:
        print("\n❌ ERROR: El servidor Flask no está corriendo")
        print("Por favor, ejecuta 'python app.py' en otra terminal")
        return
    
    # Buscar imágenes en la carpeta uploads
    uploads_dir = Path("uploads")
    
    if not uploads_dir.exists():
        print(f"\n⚠️  La carpeta 'uploads' no existe.")
        print("Por favor, sube imágenes a través de la interfaz web primero.")
        print("Abre http://127.0.0.1:5000 en tu navegador")
        return
    
    # Obtener todas las imágenes
    image_files = list(uploads_dir.glob("*.jpg")) + \
                  list(uploads_dir.glob("*.jpeg")) + \
                  list(uploads_dir.glob("*.png")) + \
                  list(uploads_dir.glob("*.webp"))
    
    if not image_files:
        print(f"\n⚠️  No se encontraron imágenes en la carpeta 'uploads'")
        print("Por favor, sube imágenes a través de la interfaz web primero.")
        print("Abre http://127.0.0.1:5000 en tu navegador")
        return
    
    print(f"\nSe encontraron {len(image_files)} imagen(es) para analizar\n")
    
    # Probar cada imagen
    results = []
    for i, image_file in enumerate(image_files, 1):
        result = test_image(str(image_file), f"Imagen {i}")
        if result:
            results.append({
                'filename': image_file.name,
                'result': result
            })
    
    # Resumen final
    print("\n" + "="*80)
    print("📊 RESUMEN DE RESULTADOS")
    print("="*80)
    
    ai_generated = sum(1 for r in results if r['result'].get('is_ai_generated'))
    real_images = len(results) - ai_generated
    
    print(f"\nTotal de imágenes analizadas: {len(results)}")
    print(f"🤖 Generadas con IA: {ai_generated}")
    print(f"📸 Imágenes reales: {real_images}")
    
    print("\nDetalle:")
    for r in results:
        verdict = "IA" if r['result'].get('is_ai_generated') else "REAL"
        confidence = r['result'].get('confidence', 0) * 100
        print(f"  {r['filename']:30s} → {verdict:6s} ({confidence:5.1f}%)")

if __name__ == "__main__":
    main()
