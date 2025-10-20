"""
Script para ver información detallada de las imágenes
"""
from PIL import Image
import os
from pathlib import Path

uploads_dir = Path("uploads")
image_files = sorted(list(uploads_dir.glob("*.jpg")) + 
                    list(uploads_dir.glob("*.jpeg")) + 
                    list(uploads_dir.glob("*.png")))

print("\n" + "="*80)
print("📸 INFORMACIÓN DE IMÁGENES EN UPLOADS")
print("="*80 + "\n")

for img_file in image_files:
    img = Image.open(img_file)
    file_size = os.path.getsize(img_file)
    
    print(f"Archivo: {img_file.name}")
    print(f"  Resolución: {img.width} x {img.height} px")
    print(f"  Formato: {img.format}")
    print(f"  Modo: {img.mode}")
    print(f"  Tamaño: {file_size:,} bytes ({file_size/1024:.1f} KB)")
    print(f"  Aspect Ratio: {img.width/img.height:.3f}")
    
    # Intentar obtener descripción basada en características
    ar = img.width / img.height
    if ar < 0.75 and ar > 0.68:
        print(f"  💡 Parece: Carta individual vertical")
    elif ar > 1.2 and ar < 1.6:
        print(f"  💡 Parece: Foto de múltiples objetos/sobres")
    elif ar > 0.75 and ar < 0.82:
        print(f"  💡 Parece: Carta en cápsula PSA o similar")
    
    print()
