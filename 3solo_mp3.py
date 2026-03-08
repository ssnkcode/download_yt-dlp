#!/usr/bin/env python3
"""
Módulo simplificado para descargar audio de YouTube con yt-dlp
Solo descarga el tema de la URL específica
"""

import os
import subprocess
import sys

def verificar_yt_dlp():
    """Verifica que yt-dlp esté instalado"""
    try:
        subprocess.run(['yt-dlp', '--version'], 
                      capture_output=True, check=True)
        return True
    except:
        print("❌ yt-dlp no está instalado. Ejecuta primero la opción 2 del menú principal.")
        return False

def crear_carpeta_base():
    """Crea la carpeta 'musica' si no existe en el directorio actual"""
    carpeta_musica = os.path.join(os.getcwd(), "musica")
    if not os.path.exists(carpeta_musica):
        os.makedirs(carpeta_musica)
        print(f"📁 Carpeta creada: {carpeta_musica}")
    return carpeta_musica

def listar_subcarpetas(ruta_base):
    """Lista todas las subcarpetas disponibles en musica/"""
    try:
        carpetas = [d for d in os.listdir(ruta_base) 
                   if os.path.isdir(os.path.join(ruta_base, d))]
        return carpetas
    except:
        return []

def obtener_titulo_video(url):
    """Obtiene el título del video para usarlo como nombre por defecto"""
    try:
        print("📡 Obteniendo información del video...")
        result = subprocess.run(
            ['yt-dlp', '--get-title', '--no-warnings', url],
            capture_output=True, text=True, timeout=10
        )
        if result.returncode == 0 and result.stdout.strip():
            return result.stdout.strip()
    except:
        pass
    return None

def descargar_audio():
    """Función principal para descargar audio - Versión simplificada"""
    
    print("\n" + "=" * 60)
    print("🎵 DESCARGA DE AUDIO SIMPLE")
    print("=" * 60)
    print("📌 Solo descarga el tema de la URL específica")
    print("-" * 60)
    
    # Verificar yt-dlp
    if not verificar_yt_dlp():
        input("\nPresiona Enter para volver al menú...")
        return
    
    # PASO 1: Ingresar URL
    url = input("\n🔗 Ingresa la URL del video: ").strip()
    if not url:
        print("❌ URL no válida")
        input("\nPresiona Enter para volver al menú...")
        return
    
    # Intentar obtener título para mostrarlo
    titulo = obtener_titulo_video(url)
    if titulo:
        print(f"🎵 Video encontrado: {titulo}")
    else:
        print("⚠️  No se pudo obtener el título del video")
    
    # PASO 2: Carpeta base (siempre musica/)
    carpeta_base = crear_carpeta_base()
    carpeta_destino = carpeta_base  # Por defecto, usar carpeta base
    
    # PASO 3: Preguntar por subcarpeta
    print(f"\n📁 Carpeta base: {carpeta_base}")
    
    # Ver si hay subcarpetas existentes
    subcarpetas = listar_subcarpetas(carpeta_base)
    
    if subcarpetas:
        print("\n📂 Subcarpetas existentes:")
        for i, carpeta in enumerate(subcarpetas, 1):
            print(f"   {i}. {carpeta}")
        print(f"   {len(subcarpetas)+1}. Crear nueva carpeta")
        print(f"   {len(subcarpetas)+2}. Usar carpeta base (sin subcarpeta)")
        
        try:
            opcion = input("\n👉 Selecciona una opción (número): ").strip()
            if opcion.isdigit():
                opcion_num = int(opcion)
                if 1 <= opcion_num <= len(subcarpetas):
                    # Usar carpeta existente
                    carpeta_destino = os.path.join(carpeta_base, subcarpetas[opcion_num-1])
                    print(f"📂 Usando carpeta: {carpeta_destino}")
                elif opcion_num == len(subcarpetas) + 1:
                    # Crear nueva carpeta
                    nombre_nueva = input("📝 Nombre de la nueva carpeta: ").strip()
                    if nombre_nueva:
                        carpeta_destino = os.path.join(carpeta_base, nombre_nueva)
                        os.makedirs(carpeta_destino, exist_ok=True)
                        print(f"✅ Carpeta creada: {carpeta_destino}")
                    else:
                        print("📂 Usando carpeta base")
                elif opcion_num == len(subcarpetas) + 2:
                    # Usar carpeta base
                    print(f"📂 Usando carpeta base: {carpeta_base}")
                else:
                    print("⚠️ Opción no válida. Usando carpeta base.")
            else:
                print("⚠️ Usando carpeta base.")
        except:
            print("⚠️ Usando carpeta base.")
    else:
        # No hay subcarpetas
        print("\n📂 No hay subcarpetas creadas")
        crear_nueva = input("❓ ¿Quieres crear una subcarpeta? (s/n): ").strip().lower()
        
        if crear_nueva in ['s', 'si', 'sí', 'y', 'yes']:
            nombre_nueva = input("📝 Nombre de la nueva carpeta: ").strip()
            if nombre_nueva:
                carpeta_destino = os.path.join(carpeta_base, nombre_nueva)
                os.makedirs(carpeta_destino, exist_ok=True)
                print(f"✅ Carpeta creada: {carpeta_destino}")
            else:
                print(f"📂 Usando carpeta base: {carpeta_base}")
        else:
            print(f"📂 Usando carpeta base: {carpeta_base}")
    
    # PASO 4: Preguntar por nombre del archivo
    nombre_archivo = None
    
    if titulo:
        # Limpiar título para nombre de archivo
        nombre_sugerido = titulo.replace('/', '-').replace('\\', '-')[:50]
        print(f"\n📝 Nombre sugerido: {nombre_sugerido}")
        print("   (Enter para usar este nombre)")
        
        nombre_personalizado = input("✏️  O escribe otro nombre: ").strip()
        if nombre_personalizado:
            # Limpiar nombre de caracteres problemáticos
            nombre_archivo = nombre_personalizado.replace('/', '-').replace('\\', '-')
        else:
            nombre_archivo = nombre_sugerido
    else:
        print("\n📝 No se pudo obtener el título del video")
        nombre_archivo = input("✏️  Escribe un nombre para el archivo: ").strip()
        if not nombre_archivo:
            nombre_archivo = "audio_descargado"
            print(f"   Usando: {nombre_archivo}")
    
    # PASO 5: Confirmar descarga
    print("\n📋 RESUMEN DE DESCARGA:")
    print(f"   📁 Carpeta: {carpeta_destino}")
    print(f"   📝 Archivo: {nombre_archivo}.mp3")
    print(f"   🔗 URL: {url}")
    if titulo:
        print(f"   🎵 Título: {titulo}")
    
    confirmar = input("\n✅ ¿Comenzar descarga? (s/n): ").strip().lower()
    if confirmar not in ['s', 'si', 'sí', 'y', 'yes']:
        print("❌ Descarga cancelada")
        input("\nPresiona Enter para volver al menú...")
        return
    
    # PASO 6: Ejecutar descarga
    comando = [
        'yt-dlp',
        '-x',  # Extraer audio
        '--audio-format', 'mp3',  # Formato MP3
        '-o', os.path.join(carpeta_destino, f'{nombre_archivo}.%(ext)s'),  # Ruta de salida
        '--no-playlist',  # IMPORTANTE: No descargar playlists
        '--embed-thumbnail',  # Incluir miniatura
        '--add-metadata',  # Añadir metadatos
        url
    ]
    
    print("\n🚀 Iniciando descarga (solo este tema)...")
    print("-" * 60)
    
    try:
        # Ejecutar descarga
        proceso = subprocess.run(comando, check=True)
        
        print("\n" + "=" * 60)
        print("✅ ¡DESCARGA COMPLETADA!")
        print("=" * 60)
        print(f"📁 Archivo guardado en: {os.path.join(carpeta_destino, nombre_archivo)}.mp3")
        
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error en la descarga: {e}")
    except KeyboardInterrupt:
        print("\n\n⚠️  Descarga interrumpida por el usuario")
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
    
    input("\nPresiona Enter para volver al menú...")

def main():
    """Función principal del módulo"""
    descargar_audio()

if __name__ == "__main__":
    main()