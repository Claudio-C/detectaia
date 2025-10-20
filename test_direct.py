"""
Script para probar el detector de IA directamente con las funciones locales
"""
import sys
import os
from pathlib import Path

# Importar la función de análisis desde app.py
sys.path.insert(0, os.path.dirname(__file__))
from app import analyze_image

def test_image(image_path, description):
    """Prueba una imagen y muestra los resultados"""
    print(f"\n{'='*80}")
    print(f"Probando: {description}")
    print(f"Archivo: {os.path.basename(image_path)}")
    print('='*80)
    
    if not os.path.exists(image_path):
        print(f"❌ ERROR: No se encontró la imagen {image_path}")
        return None
    
    try:
        result = analyze_image(image_path)
        
        if 'error' in result:
            print(f"❌ ERROR: {result['error']}")
            return None
        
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
            aspect_ratio = info['width'] / info['height'] if info['height'] > 0 else 1
            print(f"Aspect Ratio: {aspect_ratio:.3f}")
        
        # Mostrar scoring
        if 'debug' in result:
            debug = result['debug']
            print(f"\n📊 Scoring Detallado:")
            print(f"  Puntuación IA: {debug['ai_score']:.2f}")
            print(f"  Puntuación Real: {debug['real_score']:.2f}")
            print(f"  Diferencial: {debug['ai_score'] - debug['real_score']:.2f}")
        
        # Mostrar indicadores
        if 'indicators' in result and result['indicators']:
            print(f"\n🔍 Indicadores encontrados ({len(result['indicators'])}):")
            for indicator in result['indicators']:
                print(f"  {indicator}")
        else:
            print(f"\n⚠️  No se encontraron indicadores significativos")
        
        return result
        
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return None

def main():
    print("\n" + "="*80)
    print("🔍 PRUEBA DEL DETECTOR DE IMÁGENES IA - ANÁLISIS DIRECTO")
    print("="*80)
    
    # Buscar imágenes en la carpeta uploads
    uploads_dir = Path("uploads")
    
    if not uploads_dir.exists():
        print(f"\n⚠️  La carpeta 'uploads' no existe.")
        uploads_dir.mkdir(exist_ok=True)
        print("Carpeta creada. Por favor, coloca imágenes en ella.")
        return
    
    # Obtener todas las imágenes
    image_files = sorted(list(uploads_dir.glob("*.jpg")) + 
                        list(uploads_dir.glob("*.jpeg")) + 
                        list(uploads_dir.glob("*.png")) + 
                        list(uploads_dir.glob("*.webp")))
    
    if not image_files:
        print(f"\n⚠️  No se encontraron imágenes en la carpeta 'uploads'")
        return
    
    print(f"\nSe encontraron {len(image_files)} imagen(es) para analizar")
    
    # Probar cada imagen
    results = []
    for i, image_file in enumerate(image_files, 1):
        description = f"Imagen {i}: {image_file.name}"
        result = test_image(str(image_file), description)
        if result:
            results.append({
                'filename': image_file.name,
                'result': result
            })
    
    # Resumen final
    if results:
        print("\n" + "="*80)
        print("📊 RESUMEN DE RESULTADOS")
        print("="*80)
        
        ai_generated = sum(1 for r in results if r['result'].get('is_ai_generated'))
        real_images = len(results) - ai_generated
        
        print(f"\nTotal de imágenes analizadas: {len(results)}")
        print(f"🤖 Generadas con IA: {ai_generated}")
        print(f"📸 Imágenes reales: {real_images}")
        
        print(f"\n{'Archivo':<25} {'Veredicto':<12} {'Confianza':<12} {'IA Score':<10} {'Real Score'}")
        print("-" * 80)
        for r in results:
            verdict = "IA" if r['result'].get('is_ai_generated') else "REAL"
            confidence = r['result'].get('confidence', 0) * 100
            ai_score = r['result'].get('debug', {}).get('ai_score', 0)
            real_score = r['result'].get('debug', {}).get('real_score', 0)
            print(f"{r['filename']:<25} {verdict:<12} {confidence:>6.1f}%      {ai_score:>6.2f}     {real_score:>6.2f}")
        
        print("\n" + "="*80)

if __name__ == "__main__":
    main()
