# 🎵 Gestor de yt-dlp - Descarga Audio/Video desde YouTube

Suite completa para gestionar yt-dlp y descargar audio/video de YouTube de forma sencilla.

## 📋 Archivos del proyecto

- **`1nucleo.py`** - Núcleo principal que coordina todos los módulos
- **`2Auto-actualización_inteligente.py`** - Instala y actualiza yt-dlp automáticamente
- **`3solo_mp3.py`** - Descarga solo audio en formato MP3
- **`4video.py`** - Descarga videos MP4 con selección de calidad

## 🚀 Cómo usar

```bash
# Clonar el repositorio
git clone https://github.com/TU_USUARIO/download_yt-dlp.git
cd download_yt-dlp

# Ejecutar el núcleo
python3 1nucleo.py
```

🎯 Características
Módulo 1: Núcleo (1nucleo.py)
Menú principal interactivo

Coordina todos los módulos

Verifica dependencias

Módulo 2: Auto-actualización (2Auto-actualización_inteligente.py)
Instala yt-dlp si no está presente

Actualiza a la última versión

Soporte para Linux y Windows

Módulo 3: Descarga MP3 (3solo_mp3.py)
Descarga solo audio en MP3

Carpeta base: ./musica/

Permite crear/Seleccionar subcarpetas

Embed thumbnail y metadatos

Módulo 4: Descarga Video (4video.py)
Descarga videos en MP4

Carpeta base: ./videos/

Múltiples opciones de calidad:

Números: formatos específicos

Letras: b(mejor), m(mp4), a(720p), c(1080p), d(4K)

Lista formatos disponibles con tamaños

📦 Requisitos
Python 3.6 o superior

yt-dlp (se instala automáticamente)

FFmpeg (recomendado para videos)

📁 Estructura de carpetas

download_yt-dlp/
├── 1nucleo.py
├── 2Auto-actualización_inteligente.py
├── 3solo_mp3.py
├── 4video.py
├── README.md
├── musica/           (se crea automáticamente)
│   └── (tus subcarpetas)
└── videos/           (se crea automáticamente)
    └── (tus subcarpetas)

⚙️ Instalación manual de dependencias

```bash
# Si prefieres instalar manualmente
pip install yt-dlp

# FFmpeg (para videos)
# Linux:
sudo apt install ffmpeg
# Windows: descargar desde https://ffmpeg.org
```

📝 Notas
Los archivos están numerados para fácil identificación

El módulo 1 (núcleo) es el punto de entrada principal

Todos los módulos son independientes y pueden ejecutarse por separado