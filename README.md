# Detector de Imágenes IA

Aplicación web desarrollada con Flask que permite detectar si las imágenes fueron generadas con Inteligencia Artificial.

## Características

- 🔍 Análisis individual o por lotes de imágenes
- 📊 Visualización de nivel de confianza
- 🎨 Interfaz moderna y responsive
- 📁 Soporte para múltiples formatos: PNG, JPG, JPEG, GIF, WEBP
- 🚀 Análisis en tiempo real

## Instalación

1. Instalar las dependencias:
```bash
pip install -r requirements.txt
```

2. Ejecutar la aplicación:
```bash
python app.py
```

3. Abrir el navegador en: `http://localhost:5000`

## Uso

1. Arrastra o selecciona una o varias imágenes
2. Haz clic en "Analizar Imágenes"
3. Visualiza los resultados con indicadores de IA

## Estructura del Proyecto

```
detectaia/
├── app.py              # Aplicación Flask principal
├── templates/
│   └── index.html      # Interfaz web
├── uploads/            # Carpeta para imágenes subidas
├── requirements.txt    # Dependencias Python
└── README.md          # Este archivo
```

## Notas

La versión actual utiliza análisis básico de características de imagen. Para mejorar la precisión, se recomienda integrar un modelo de machine learning especializado en detección de imágenes generadas por IA.

## Mejoras Futuras

- Integración con modelos de detección de IA avanzados
- API REST para integración con otros sistemas
- Historial de análisis
- Exportación de reportes
- Soporte para análisis de video
