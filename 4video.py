#!/usr/bin/env python3
"""
Módulo para descargar videos de YouTube con yt-dlp
Características:
- Descarga en MP4 con audio
- Selección de calidad por números
- Carpeta base 'videos/'
- Crear o seleccionar subcarpetas existentes
- Listado de formatos disponibles
"""

import os
import subprocess
import sys
import json

def verificar_yt_dlp():
    """Verifica que yt-dlp esté instalado"""
    try:
        resultado = subprocess.run(['yt-dlp', '--version'], 
                                  capture_output=True, text=True, check=True)
        print(f"✅ yt-dlp versión {resultado.stdout.strip()} encontrado")
        return True
    except:
        print("❌ yt-dlp no está instalado.")
        print("   Por favor, ejecuta primero la opción de instalar/actualizar en nucleo.py")
        return False

def verificar_ffmpeg():
    """Verifica que FFmpeg esté instalado (necesario para combinar video/audio)"""
    try:
        subprocess.run(['ffmpeg', '-version'], 
                      capture_output=True, check=True)
        return True
    except:
        print("⚠️  FFmpeg no está instalado.")
        print("   Sin FFmpeg, algunas calidades pueden no combinar correctamente.")
        print("   Instalación rápida: sudo apt install ffmpeg (Linux) o desde ffmpeg.org (Windows)")
        return False

def crear_carpeta_base():
    """Crea la carpeta 'videos' si no existe"""
    carpeta_videos = os.path.join(os.getcwd(), "videos")
    if not os.path.exists(carpeta_videos):
        os.makedirs(carpeta_videos)
        print(f"📁 Carpeta base creada: {carpeta_videos}")
    return carpeta_videos

def listar_subcarpetas(ruta_base):
    """Lista todas las subcarpetas disponibles"""
    try:
        carpetas = [d for d in os.listdir(ruta_base) 
                   if os.path.isdir(os.path.join(ruta_base, d))]
        return sorted(carpetas)  # Ordenar alfabéticamente
    except:
        return []

def obtener_info_video(url):
    """Obtiene información del video (título y formatos disponibles)"""
    try:
        print("\n📡 Obteniendo información del video...")
        
        # Obtener título
        titulo_cmd = ['yt-dlp', '--get-title', '--no-warnings', url]
        titulo = subprocess.run(titulo_cmd, capture_output=True, text=True, timeout=15)
        
        # Obtener formatos en JSON para procesarlos mejor
        formatos_cmd = ['yt-dlp', '-J', '--no-warnings', url]
        formatos_json = subprocess.run(formatos_cmd, capture_output=True, text=True, timeout=15)
        
        if formatos_json.returncode == 0:
            data = json.loads(formatos_json.stdout)
            
            # Extraer formatos de video con audio
            formatos_video = []
            for f in data.get('formats', []):
                # Filtramos solo formatos que tengan video (y preferiblemente audio)
                if f.get('vcodec') != 'none':
                    formato = {
                        'format_id': f.get('format_id'),
                        'ext': f.get('ext'),
                        'height': f.get('height', 0),
                        'width': f.get('width', 0),
                        'fps': f.get('fps', ''),
                        'vcodec': f.get('vcodec', ''),
                        'acodec': f.get('acodec', 'none'),
                        'filesize': f.get('filesize', 0),
                        'tbr': f.get('tbr', 0)  # Tasa de bits total
                    }
                    
                    # Clasificar por tipo
                    if formato['acodec'] != 'none':
                        formato['tipo'] = '🎬 Video + Audio'
                    else:
                        formato['tipo'] = '🎥 Solo Video'
                    
                    formatos_video.append(formato)
            
            # Ordenar por calidad (altura) de mayor a menor
            formatos_video.sort(key=lambda x: (x['height'] if x['height'] else 0, x['tbr']), reverse=True)
            
            titulo_str = titulo.stdout.strip() if titulo.returncode == 0 else "Título no disponible"
            return titulo_str, formatos_video
        else:
            return titulo.stdout.strip() if titulo.returncode == 0 else None, []
            
    except subprocess.TimeoutExpired:
        print("⏰ Tiempo de espera agotado")
        return None, []
    except Exception as e:
        print(f"⚠️ Error obteniendo información: {e}")
        return None, []

def mostrar_formatos(formatos):
    """Muestra los formatos disponibles de manera organizada"""
    print("\n" + "=" * 70)
    print("📊 FORMATOS DE VIDEO DISPONIBLES")
    print("=" * 70)
    print(f"{'#':<3} {'ID':<6} {'TIPO':<15} {'CALIDAD':<10} {'FPS':<5} {'EXT':<6} {'TAMAÑO':<10}")
    print("-" * 70)
    
    opciones = []
    video_audio = []
    solo_video = []
    
    # Separar formatos con audio y solo video
    for i, f in enumerate(formatos, 1):
        if f['tipo'] == '🎬 Video + Audio':
            video_audio.append((i, f))
        else:
            solo_video.append((i, f))
    
    # Mostrar primeros 10 de video+audio (los mejores)
    print("🔊 FORMATOS RECOMENDADOS (Video + Audio incluido):")
    for i, f in video_audio[:10]:  # Mostrar solo los primeros 10 para no saturar
        calidad = f"{f['height']}p" if f['height'] else "Desconocida"
        if f['width'] and f['height']:
            calidad = f"{f['height']}p"
        
        fps = f"{f['fps']}fps" if f['fps'] else ""
        
        tamaño = ""
        if f['filesize']:
            if f['filesize'] > 1024*1024*1024:
                tamaño = f"{f['filesize']/(1024*1024*1024):.1f}GB"
            else:
                tamaño = f"{f['filesize']/(1024*1024):.1f}MB"
        
        print(f"{i:<3} {f['format_id']:<6} {f['tipo']:<15} {calidad:<10} {fps:<5} {f['ext']:<6} {tamaño}")
        opciones.append(f)
    
    # Mostrar algunos formatos solo video
    if solo_video:
        print("\n🎥 FORMATOS SOLO VIDEO (requieren audio separado):")
        for i, f in solo_video[:5]:  # Mostrar solo los primeros 5
            calidad = f"{f['height']}p" if f['height'] else "Desconocida"
            fps = f"{f['fps']}fps" if f['fps'] else ""
            print(f"{i:<3} {f['format_id']:<6} {f['tipo']:<15} {calidad:<10} {fps:<5} {f['ext']:<6}")
            opciones.append(f)
    
    print("-" * 70)
    print("📌 Opciones especiales:")
    print("   b  → Mejor calidad (automático)")
    print("   a  → Audio + Video en 720p")
    print("   c  → Audio + Video en 1080p")
    print("   d  → Audio + Video en 4K (si disponible)")
    print("   s  → Solo video (mejor calidad, sin audio)")
    print("   m  → MP4 con mejor calidad disponible (recomendado)")
    print("   q  → Calidad personalizada (preguntará altura)")
    print("=" * 70)
    
    return opciones

def seleccionar_carpeta_destino(carpeta_base):
    """Maneja la selección o creación de subcarpetas"""
    print(f"\n📁 Carpeta base: {carpeta_base}")
    
    # Listar subcarpetas existentes
    subcarpetas = listar_subcarpetas(carpeta_base)
    
    if subcarpetas:
        print("\n📂 SUBCARPETAS EXISTENTES:")
        for i, carpeta in enumerate(subcarpetas, 1):
            print(f"   {i}. {carpeta}")
        print(f"   {len(subcarpetas)+1}. ➕ Crear nueva carpeta")
        print(f"   {len(subcarpetas)+2}. 📁 Usar carpeta base (sin subcarpeta)")
        
        while True:
            try:
                opcion = input("\n👉 Selecciona una opción (número): ").strip()
                if opcion.isdigit():
                    opcion_num = int(opcion)
                    if 1 <= opcion_num <= len(subcarpetas):
                        # Usar carpeta existente
                        carpeta_destino = os.path.join(carpeta_base, subcarpetas[opcion_num-1])
                        print(f"✅ Usando carpeta: {carpeta_destino}")
                        return carpeta_destino
                    elif opcion_num == len(subcarpetas) + 1:
                        # Crear nueva carpeta
                        return crear_nueva_carpeta(carpeta_base)
                    elif opcion_num == len(subcarpetas) + 2:
                        # Usar carpeta base
                        print(f"✅ Usando carpeta base: {carpeta_base}")
                        return carpeta_base
                    else:
                        print("❌ Número fuera de rango")
                else:
                    print("❌ Por favor, ingresa un número válido")
            except ValueError:
                print("❌ Entrada no válida")
    else:
        print("\n📂 No hay subcarpetas creadas")
        crear = input("❓ ¿Quieres crear una subcarpeta? (s/n): ").strip().lower()
        if crear in ['s', 'si', 'sí', 'y', 'yes']:
            return crear_nueva_carpeta(carpeta_base)
        else:
            print(f"✅ Usando carpeta base: {carpeta_base}")
            return carpeta_base

def crear_nueva_carpeta(carpeta_base):
    """Crea una nueva subcarpeta"""
    while True:
        nombre = input("📝 Nombre de la nueva carpeta: ").strip()
        if nombre:
            # Limpiar nombre de caracteres problemáticos
            nombre_limpio = "".join(c for c in nombre if c.isalnum() or c in (' ', '-', '_')).rstrip()
            if not nombre_limpio:
                nombre_limpio = "sin_nombre"
            
            carpeta_nueva = os.path.join(carpeta_base, nombre_limpio)
            try:
                os.makedirs(carpeta_nueva, exist_ok=True)
                print(f"✅ Carpeta creada: {carpeta_nueva}")
                return carpeta_nueva
            except Exception as e:
                print(f"❌ Error al crear carpeta: {e}")
        else:
            print("❌ El nombre no puede estar vacío")

def construir_comando_descarga(opcion_formato, url, carpeta_destino, nombre_archivo, formatos_disponibles):
    """Construye el comando de yt-dlp según la opción elegida"""
    
    # Escapar caracteres especiales en el nombre
    nombre_seguro = "".join(c for c in nombre_archivo if c.isalnum() or c in (' ', '-', '_', '.')).rstrip()
    if not nombre_seguro:
        nombre_seguro = "video_descargado"
    
    output_path = os.path.join(carpeta_destino, f"{nombre_seguro}.%(ext)s")
    
    # Comando base
    cmd = ['yt-dlp']
    
    # Configurar según opción
    if opcion_formato == 'b' or opcion_formato == 'mejor':
        # Mejor calidad (puede no ser MP4)
        cmd.extend(['-f', 'bestvideo+bestaudio/best'])
        
    elif opcion_formato == 'm' or opcion_formato == 'mp4':
        # Mejor calidad en MP4
        cmd.extend(['-f', 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best'])
        cmd.extend(['--merge-output-format', 'mp4'])
        
    elif opcion_formato == 'a' or opcion_formato == '720p':
        # 720p
        cmd.extend(['-f', 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best'])
        cmd.extend(['--merge-output-format', 'mp4'])
        
    elif opcion_formato == 'c' or opcion_formato == '1080p':
        # 1080p
        cmd.extend(['-f', 'bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best'])
        cmd.extend(['--merge-output-format', 'mp4'])
        
    elif opcion_formato == 'd' or opcion_formato == '4k':
        # 4K
        cmd.extend(['-f', 'bestvideo[height<=2160][ext=mp4]+bestaudio[ext=m4a]/best[height<=2160][ext=mp4]/best'])
        cmd.extend(['--merge-output-format', 'mp4'])
        
    elif opcion_formato == 's' or opcion_formato == 'solo_video':
        # Solo video (mejor calidad)
        cmd.extend(['-f', 'bestvideo[ext=mp4]'])
        
    elif opcion_formato == 'q' or opcion_formato == 'personalizada':
        # Calidad personalizada
        try:
            altura = input("📏 Altura deseada (ej: 480, 720, 1080, 2160): ").strip()
            if altura.isdigit():
                cmd.extend(['-f', f'bestvideo[height<={altura}][ext=mp4]+bestaudio[ext=m4a]/best[height<={altura}][ext=mp4]/best'])
                cmd.extend(['--merge-output-format', 'mp4'])
            else:
                print("⚠️ Altura no válida, usando 720p")
                cmd.extend(['-f', 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best'])
                cmd.extend(['--merge-output-format', 'mp4'])
        except:
            cmd.extend(['-f', 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best'])
            cmd.extend(['--merge-output-format', 'mp4'])
    
    elif opcion_formato.isdigit() and 1 <= int(opcion_formato) <= len(formatos_disponibles):
        # Selección por número de la lista
        idx = int(opcion_formato) - 1
        formato_sel = formatos_disponibles[idx]
        format_id = formato_sel['format_id']
        
        if formato_sel['tipo'] == '🎬 Video + Audio':
            # Ya incluye audio
            cmd.extend(['-f', format_id])
        else:
            # Solo video, buscar mejor audio para combinar
            cmd.extend(['-f', f"{format_id}+bestaudio[ext=m4a]/bestaudio"])
            cmd.extend(['--merge-output-format', 'mp4'])
    else:
        # Por defecto: MP4 con buena calidad
        print("⚠️ Opción no reconocida, usando configuración por defecto (MP4 720p)")
        cmd.extend(['-f', 'bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best'])
        cmd.extend(['--merge-output-format', 'mp4'])
    
    # Añadir opciones comunes
    cmd.extend([
        '-o', output_path,
        '--embed-thumbnail',  # Incluir miniatura
        '--add-metadata',      # Añadir metadatos
        '--no-playlist',       # No descargar playlists
        url
    ])
    
    return cmd

def descargar_video():
    """Función principal para descargar videos"""
    
    print("\n" + "=" * 70)
    print("🎬  DESCARGA DE VIDEOS MP4  🎬")
    print("=" * 70)
    
    # Verificar requisitos
    if not verificar_yt_dlp():
        input("\nPresiona Enter para volver...")
        return
    
    ffmpeg_instalado = verificar_ffmpeg()
    if not ffmpeg_instalado:
        print("⚠️  Continuando sin FFmpeg (algunas funciones pueden no funcionar)")
    
    # PASO 1: Ingresar URL
    url = input("\n🔗 Ingresa la URL del video: ").strip()
    if not url:
        print("❌ URL no válida")
        input("\nPresiona Enter para volver...")
        return
    
    # PASO 2: Obtener información del video
    titulo, formatos = obtener_info_video(url)
    
    if titulo:
        print(f"\n🎬 Título: {titulo}")
    else:
        print("\n⚠️ No se pudo obtener el título del video")
    
    # PASO 3: Mostrar formatos disponibles
    if formatos:
        opciones_formatos = mostrar_formatos(formatos)
        
        # Seleccionar formato
        print("\n🎯 SELECCIÓN DE CALIDAD:")
        opcion_formato = input("👉 Elige una opción (número/letra): ").strip().lower()
        
        # PASO 4: Carpeta de destino
        carpeta_base = crear_carpeta_base()
        carpeta_destino = seleccionar_carpeta_destino(carpeta_base)
        
        # PASO 5: Nombre del archivo
        print(f"\n📝 Video encontrado: {titulo if titulo else 'Video'}")
        nombre_sugerido = (titulo if titulo else "video_descargado").replace('/', '-').replace('\\', '-')[:60]
        
        print(f"\n📝 Nombre sugerido: {nombre_sugerido}")
        print("   (Enter para usar este nombre)")
        nombre_personalizado = input("✏️  O escribe otro nombre: ").strip()
        
        nombre_archivo = nombre_personalizado if nombre_personalizado else nombre_sugerido
        
        # PASO 6: Confirmar descarga
        print("\n📋 RESUMEN DE DESCARGA:")
        print(f"   📁 Carpeta: {carpeta_destino}")
        print(f"   📝 Archivo: {nombre_archivo}.mp4 (o formato correspondiente)")
        print(f"   🔗 URL: {url}")
        print(f"   🎯 Opción elegida: {opcion_formato}")
        
        confirmar = input("\n✅ ¿Comenzar descarga? (s/n): ").strip().lower()
        if confirmar not in ['s', 'si', 'sí', 'y', 'yes']:
            print("❌ Descarga cancelada")
            input("\nPresiona Enter para volver...")
            return
        
        # PASO 7: Construir y ejecutar comando
        comando = construir_comando_descarga(
            opcion_formato, url, carpeta_destino, 
            nombre_archivo, opciones_formatos
        )
        
        print("\n🚀 INICIANDO DESCARGA...")
        print("-" * 70)
        print("Comando:", ' '.join(comando))
        print("-" * 70)
        
        try:
            # Ejecutar descarga
            proceso = subprocess.run(comando)
            
            if proceso.returncode == 0:
                print("\n" + "=" * 70)
                print("✅ ¡DESCARGA COMPLETADA EXITOSAMENTE!")
                print("=" * 70)
                print(f"📁 Video guardado en: {carpeta_destino}")
            else:
                print("\n❌ La descarga terminó con errores")
                
        except subprocess.CalledProcessError as e:
            print(f"\n❌ Error en la descarga: {e}")
        except KeyboardInterrupt:
            print("\n\n⚠️ Descarga interrumpida por el usuario")
        except Exception as e:
            print(f"\n❌ Error inesperado: {e}")
    else:
        print("\n❌ No se pudieron obtener los formatos del video")
        print("   Posibles causas:")
        print("   - La URL no es válida")
        print("   - El video es privado o está restringido")
        print("   - Problemas de conexión")
    
    input("\nPresiona Enter para volver al menú principal...")

def main():
    """Función principal del módulo"""
    descargar_video()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Módulo interrumpido por el usuario")
        sys.exit(0)