from flask import Flask, render_template, request, jsonify
import os
from werkzeug.utils import secure_filename
import base64
from PIL import Image
import io

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# Crear carpeta de uploads si no existe
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

def analyze_image(image_path):
    """
    Analiza una imagen para detectar si fue generada con IA.
    Utiliza múltiples heurísticas para determinar la probabilidad.
    """
    try:
        img = Image.open(image_path)
        width, height = img.size
        
        analysis = {
            'is_ai_generated': False,
            'confidence': 0.0,
            'indicators': [],
            'image_info': {
                'width': width,
                'height': height,
                'format': img.format,
                'mode': img.mode
            }
        }
        
        indicators = []
        ai_score = 0.0
        real_score = 0.0
        
        # Obtener tamaño de archivo temprano para usarlo en múltiples análisis
        import os
        file_size = os.path.getsize(image_path)
        
        # 1. Análisis de resolución
        aspect_ratio = width / height if height > 0 else 1
        
        # Resoluciones típicas de IA generativa
        if width == height and width in [512, 768, 1024, 2048]:
            indicators.append("⚠️ Resolución cuadrada típica de IA generativa")
            ai_score += 0.25
        
        # Resoluciones de fotografía real (16:9, 4:3, 3:2)
        if 1.3 < aspect_ratio < 1.35 or 1.77 < aspect_ratio < 1.78 or 1.49 < aspect_ratio < 1.51:
            indicators.append("✓ Aspect ratio común en fotografía real")
            real_score += 0.15
        
        # 2. Análisis de textura y complejidad
        img_array = img.convert('RGB')
        pixels = list(img_array.getdata())
        
        # Calcular varianza de color
        if len(pixels) > 0:
            r_vals = [p[0] for p in pixels[:10000]]  # Muestra
            g_vals = [p[1] for p in pixels[:10000]]
            b_vals = [p[2] for p in pixels[:10000]]
            
            import statistics
            r_var = statistics.variance(r_vals) if len(r_vals) > 1 else 0
            g_var = statistics.variance(g_vals) if len(g_vals) > 1 else 0
            b_var = statistics.variance(b_vals) if len(b_vals) > 1 else 0
            
            avg_variance = (r_var + g_var + b_var) / 3
            
            # IA tiende a tener colores muy saturados y varianza extrema
            if avg_variance > 4000:
                indicators.append("⚠️ Alta varianza de color (típico de IA con colores vibrantes)")
                ai_score += 0.30
            
            # Fotografías reales tienen varianza moderada
            if 1000 < avg_variance < 3500:
                indicators.append("✓ Varianza de color típica de fotografía real")
                real_score += 0.15
        
        # 2.5 Análisis de modo de color
        if img.mode == 'RGBA':
            # RGBA con alta varianza es muy sospechoso
            if avg_variance > 3500:
                indicators.append("⚠️ RGBA con colores artificiales (típico de renders/IA)")
                ai_score += 0.25
        
        # 3. Análisis de metadatos EXIF
        has_exif = False
        try:
            exif_data = img._getexif()
            if exif_data and len(exif_data) > 5:
                has_exif = True
                indicators.append("✓ Contiene metadatos EXIF de cámara (foto real)")
                real_score += 0.35
            elif exif_data and len(exif_data) > 0:
                indicators.append("⚠️ Metadatos EXIF mínimos")
                ai_score += 0.05
        except:
            pass
        
        if not has_exif:
            # No tener EXIF no es tan determinante para capturas/scans
            if img.format == 'JPEG' and width < 2000 and height < 2000:
                indicators.append("⚠️ JPEG sin EXIF (puede ser scan o captura)")
                ai_score += 0.08
            else:
                indicators.append("⚠️ Sin metadatos EXIF")
                ai_score += 0.12
        
        # 4. Análisis de formato y compresión
        if img.format == 'JPEG':
            # JPEG es común en fotos reales
            indicators.append("✓ Formato JPEG (típico de fotografía)")
            real_score += 0.12
        elif img.format == 'PNG':
            # PNG puede ser captura de alta calidad o IA
            # Verificar si tiene características de foto real
            if file_size > 300000 and (0.65 < aspect_ratio < 0.82):
                # PNG grande con proporción de carta = probable captura de calidad
                indicators.append("✓ PNG de alta calidad con proporción de carta")
                real_score += 0.18
            else:
                indicators.append("⚠️ Formato PNG sin compresión (común en IA)")
                ai_score += 0.12
        elif img.format == 'WEBP':
            indicators.append("Formato WebP (neutral)")
        
        # 5. Análisis de bordes y artefactos
        # Convertir a escala de grises para análisis
        gray = img.convert('L')
        
        # Detectar si la imagen tiene bordes muy limpios (típico de renders/IA)
        # o ruido natural (típico de fotos)
        width_sample = min(width, 100)
        height_sample = min(height, 100)
        
        # 6. Análisis de tamaño de archivo vs resolución
        pixels_total = width * height
        bytes_per_pixel = file_size / pixels_total if pixels_total > 0 else 0
        
        # Fotos reales de productos suelen tener buen tamaño
        if file_size > 1500000:  # > 1.5MB
            indicators.append("✓ Archivo de gran tamaño (probable foto real de calidad)")
            real_score += 0.20
        elif file_size > 500000:  # > 500KB
            indicators.append("✓ Tamaño de archivo razonable")
            real_score += 0.10
        
        # IA generada a menudo tiene alta calidad con poco ruido pero archivos pequeños
        if bytes_per_pixel < 0.3 and img.format == 'JPEG' and file_size < 500000:
            indicators.append("⚠️ Compresión muy alta para JPEG (posible generación)")
            ai_score += 0.15
        
        # PNG grandes pueden ser capturas reales
        if img.format == 'PNG' and file_size > 400000:
            indicators.append("✓ PNG de gran tamaño (probable captura de alta calidad)")
            real_score += 0.18
            # Reducir penalización de PNG para capturas de calidad
            if 0.65 < aspect_ratio < 0.82:
                real_score += 0.12
                ai_score = max(0, ai_score - 0.15)
        
        # 7. Detección de patrones artificiales
        # Las IAs suelen generar colores extremadamente saturados o patrones irreales
        if width > 600 and height > 600:
            # Solo para imágenes medianas/grandes
            if avg_variance > 4500:
                indicators.append("⚠️ Varianza extrema de color (patrón artificial)")
                ai_score += 0.30
            elif avg_variance > 3800:
                indicators.append("⚠️ Colores muy saturados (posible generación)")
                ai_score += 0.20
        elif 500 < width < 700 and 400 < height < 600:
            # Imágenes medianas con alta varianza también sospechosas
            if avg_variance > 3800:
                indicators.append("⚠️ Imagen mediana con colores artificiales")
                ai_score += 0.25
        
        # 8. Análisis específico para cartas coleccionables y productos
        # Cartas reales tienen proporciones muy específicas
        card_ratio_standard = 0.7  # Proporción típica de cartas
        card_ratio_tolerance = 0.05
        
        if abs(aspect_ratio - card_ratio_standard) < card_ratio_tolerance:
            indicators.append("✓ Proporción exacta de carta coleccionable estándar")
            real_score += 0.25
        elif 0.65 < aspect_ratio < 0.75:
            indicators.append("✓ Proporción de carta coleccionable")
            real_score += 0.18
        
        # Fotos de productos empacados (sobres, cajas)
        if 1.2 < aspect_ratio < 1.5 and img.format == 'PNG':
            indicators.append("✓ Proporción común en fotografía de productos")
            real_score += 0.12
        
        # Detección de múltiples objetos organizados (típico de fotos de colección)
        if width > 800 and height > 600 and 1.2 < aspect_ratio < 1.6:
            indicators.append("✓ Dimensiones típicas de fotografía de colección")
            real_score += 0.10
        
        # Calcular puntuación final
        confidence = (ai_score - real_score + 1) / 2  # Normalizar entre 0 y 1
        confidence = max(0.0, min(1.0, confidence))  # Asegurar rango [0,1]
        
        analysis['confidence'] = confidence
        analysis['is_ai_generated'] = confidence > 0.55
        analysis['indicators'] = indicators
        
        # Agregar información de scoring para debug
        analysis['debug'] = {
            'ai_score': round(ai_score, 2),
            'real_score': round(real_score, 2)
        }
        
        return analysis
        
    except Exception as e:
        return {
            'error': str(e),
            'is_ai_generated': None,
            'confidence': 0.0,
            'indicators': []
        }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({'error': 'No se encontró archivo'}), 400
    
    file = request.files['file']
    
    if file.filename == '':
        return jsonify({'error': 'No se seleccionó archivo'}), 400
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Analizar imagen
        result = analyze_image(filepath)
        
        # Convertir imagen a base64 para mostrar en frontend
        with open(filepath, 'rb') as img_file:
            img_data = base64.b64encode(img_file.read()).decode('utf-8')
            result['image_data'] = f"data:image/{filename.rsplit('.', 1)[1].lower()};base64,{img_data}"
        
        result['filename'] = filename
        
        return jsonify(result)
    
    return jsonify({'error': 'Tipo de archivo no permitido'}), 400

@app.route('/batch-analyze', methods=['POST'])
def batch_analyze():
    if 'files[]' not in request.files:
        return jsonify({'error': 'No se encontraron archivos'}), 400
    
    files = request.files.getlist('files[]')
    results = []
    
    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            # Analizar imagen
            result = analyze_image(filepath)
            
            # Convertir imagen a base64
            with open(filepath, 'rb') as img_file:
                img_data = base64.b64encode(img_file.read()).decode('utf-8')
                result['image_data'] = f"data:image/{filename.rsplit('.', 1)[1].lower()};base64,{img_data}"
            
            result['filename'] = filename
            results.append(result)
    
    return jsonify({'results': results})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
