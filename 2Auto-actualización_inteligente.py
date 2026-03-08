#!/usr/bin/env python3
"""
Instalador y actualizador automático de yt-dlp y ffmpeg
Soporte multiplataforma: Linux (apt/pip) y Windows (winget/pip)
"""

import os
import sys
import platform
import subprocess
import urllib.request
import json
import time
from datetime import datetime, timedelta

# ===== CONFIGURACIÓN =====
CHECK_UPDATE_DAYS = 7  # Verificar actualizaciones cada 7 días
# ========================

def verificar_y_auto_sudo():
    """Verifica si tiene permisos y se reinicia con sudo si es necesario (solo Linux)"""
    
    if platform.system() != "Linux":
        return True
    
    if os.geteuid() == 0:
        return True
    
    print("🔄 Se requieren permisos de superusuario...")
    print("   Reiniciando con sudo...\n")
    
    args = ['sudo', sys.executable] + sys.argv
    os.execvp('sudo', args)
    return False

def get_ultima_actualizacion():
    """Obtiene la fecha de la última actualización"""
    archivo_registro = os.path.expanduser("~/.media-tools-update-check")
    
    if os.path.exists(archivo_registro):
        with open(archivo_registro, 'r') as f:
            fecha_str = f.read().strip()
            try:
                return datetime.fromisoformat(fecha_str)
            except:
                pass
    return None

def guardar_ultima_actualizacion():
    """Guarda la fecha de la última actualización"""
    archivo_registro = os.path.expanduser("~/.media-tools-update-check")
    with open(archivo_registro, 'w') as f:
        f.write(datetime.now().isoformat())

def debe_actualizar():
    """Verifica si debe comprobar actualizaciones según el tiempo transcurrido"""
    ultima = get_ultima_actualizacion()
    if not ultima:
        return True
    
    dias_transcurridos = (datetime.now() - ultima).days
    return dias_transcurridos >= CHECK_UPDATE_DAYS

def preguntar_instalacion(programa):
    """Pregunta al usuario si desea instalar un programa"""
    while True:
        respuesta = input(f"\n❓ ¿Deseas instalar {programa}? (S/n): ").strip().lower()
        if respuesta in ['', 's', 'si', 'sí', 'y', 'yes']:
            return True
        elif respuesta in ['n', 'no']:
            return False
        print("   Por favor, responde S (si) o N (no)")

def verificar_ffmpeg():
    """Verifica si ffmpeg está instalado"""
    try:
        resultado = subprocess.run(['ffmpeg', '-version'], 
                                 capture_output=True, text=True)
        if resultado.returncode == 0:
            version = resultado.stdout.split('\n')[0].split('version')[1].strip().split()[0]
            print(f"✅ ffmpeg detectado (versión {version})")
            return True, version
    except:
        pass
    print("❌ ffmpeg no detectado")
    return False, None

def verificar_yt_dlp():
    """Verifica si yt-dlp está instalado"""
    try:
        resultado = subprocess.run(['yt-dlp', '--version'], 
                                 capture_output=True, text=True)
        if resultado.returncode == 0:
            version = resultado.stdout.strip()
            print(f"✅ yt-dlp detectado (versión {version})")
            return True, version
    except:
        pass
    print("❌ yt-dlp no detectado")
    return False, None

def verificar_winget():
    """Verifica si winget está disponible en Windows"""
    if platform.system() != "Windows":
        return False
    
    try:
        resultado = subprocess.run(['winget', '--version'], 
                                 capture_output=True, text=True)
        return resultado.returncode == 0
    except:
        return False

def instalar_ffmpeg_windows():
    """Instala ffmpeg en Windows usando winget o manual"""
    print("\n📥 Instalando ffmpeg en Windows...")
    
    # Intentar con winget primero
    if verificar_winget():
        print("   Usando winget...")
        try:
            subprocess.run(['winget', 'install', 'ffmpeg', '--accept-package-agreements'], 
                         check=True)
            print("✅ ffmpeg instalado con winget")
            return True
        except:
            print("   ⚠️  Falló winget, intentando método alternativo...")
    
    # Si winget falla, intentar con pip (ffmpeg-python no es lo mismo pero ayuda)
    print("   Intentando con pip...")
    try:
        subprocess.run([sys.executable, '-m', 'pip', 'install', 'ffmpeg-python'], check=True)
        print("✅ ffmpeg-python instalado (versión Python)")
        print("   ⚠️  Necesitarás instalar ffmpeg manualmente desde: https://ffmpeg.org/download.html")
        return False
    except:
        print("❌ Error en instalación")
        return False

def instalar_ffmpeg_linux():
    """Instala ffmpeg en Linux usando apt"""
    print("\n📥 Instalando ffmpeg en Linux...")
    
    try:
        subprocess.run(['sudo', 'apt', 'update'], check=True, capture_output=True)
        subprocess.run(['sudo', 'apt', 'install', '-y', 'ffmpeg'], check=True)
        print("✅ ffmpeg instalado correctamente")
        return True
    except Exception as e:
        print(f"❌ Error instalando ffmpeg: {e}")
        return False

def instalar_ffmpeg():
    """Instala ffmpeg según el sistema operativo"""
    sistema = platform.system()
    
    if sistema == "Windows":
        return instalar_ffmpeg_windows()
    elif sistema == "Linux":
        return instalar_ffmpeg_linux()
    else:
        print(f"❌ Sistema no soportado: {sistema}")
        return False

def actualizar_ffmpeg():
    """Actualiza ffmpeg a la última versión"""
    sistema = platform.system()
    print("🔄 Verificando actualizaciones de ffmpeg...")
    
    # Verificar versión actual
    instalado, version_actual = verificar_ffmpeg()
    if not instalado:
        return False
    
    if sistema == "Windows":
        if verificar_winget():
            try:
                print("   Buscando actualizaciones con winget...")
                subprocess.run(['winget', 'upgrade', 'ffmpeg'], check=True)
                print("✅ ffmpeg actualizado")
                return True
            except:
                print("   No hay actualizaciones disponibles o falló winget")
        else:
            print("   ℹ️  Actualización manual requerida desde ffmpeg.org")
    
    elif sistema == "Linux":
        try:
            subprocess.run(['sudo', 'apt', 'update'], check=True, capture_output=True)
            resultado = subprocess.run(['sudo', 'apt', 'install', '--only-upgrade', '-y', 'ffmpeg'], 
                                     check=True, capture_output=True)
            if "upgraded" in resultado.stdout.decode():
                print("✅ ffmpeg actualizado")
            else:
                print("✅ ffmpeg ya está en la última versión")
            return True
        except Exception as e:
            print(f"❌ Error actualizando ffmpeg: {e}")
    
    return False

def verificar_version_remota_ytdlp():
    """Verifica la última versión de yt-dlp en GitHub"""
    try:
        api_url = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
        with urllib.request.urlopen(api_url, timeout=10) as response:
            data = json.loads(response.read().decode())
            return data.get('tag_name', '').replace('yt-dlp-', '')
    except Exception as e:
        print(f"⚠️  No se pudo verificar versión remota: {e}")
        return None

def actualizar_yt_dlp():
    """Actualiza yt-dlp a la última versión"""
    sistema = platform.system()
    
    print("\n🔄 Verificando actualizaciones de yt-dlp...")
    
    # Verificar versión actual
    instalado, version_actual = verificar_yt_dlp()
    
    # Verificar si debe actualizar
    if not debe_actualizar():
        print(f"✅ Última comprobación fue hace menos de {CHECK_UPDATE_DAYS} días")
        return True
    
    # Verificar versión remota
    version_remota = verificar_version_remota_ytdlp()
    if version_remota:
        print(f"📌 Última versión disponible: {version_remota}")
        if version_actual == version_remota:
            print("✅ Ya tienes la última versión")
            guardar_ultima_actualizacion()
            return True
    
    print("⬆️  Actualizando yt-dlp...")
    
    try:
        if sistema == "Linux":
            # Intentar con apt primero
            if version_actual:
                try:
                    subprocess.run(['sudo', 'apt', 'update'], check=True, capture_output=True)
                    subprocess.run(['sudo', 'apt', 'install', '--only-upgrade', '-y', 'yt-dlp'], 
                                 check=True, capture_output=True)
                    print("✅ Actualización completada (apt)")
                except:
                    # Si apt falla, usar pip o update propio
                    try:
                        subprocess.run(['sudo', 'yt-dlp', '-U'], check=True)
                        print("✅ Actualización completada (yt-dlp -U)")
                    except:
                        subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'yt-dlp'], 
                                     check=True)
                        print("✅ Actualización completada (pip)")
        
        elif sistema == "Windows":
            # Intentar con winget primero
            if verificar_winget():
                try:
                    subprocess.run(['winget', 'upgrade', 'yt-dlp'], check=True)
                    print("✅ Actualización completada (winget)")
                except:
                    # Si winget falla, usar pip
                    subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'yt-dlp'], 
                                 check=True)
                    print("✅ Actualización completada (pip)")
            else:
                # Usar pip directamente
                subprocess.run([sys.executable, '-m', 'pip', 'install', '--upgrade', 'yt-dlp'], 
                             check=True)
                print("✅ Actualización completada (pip)")
        
        # Guardar fecha de actualización
        guardar_ultima_actualizacion()
        
        # Mostrar nueva versión
        resultado = subprocess.run(['yt-dlp', '--version'], 
                                 capture_output=True, text=True)
        version_nueva = resultado.stdout.strip()
        if version_actual != version_nueva:
            print(f"🎉 Actualizado de {version_actual} a {version_nueva}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en actualización: {e}")
        return False

def instalar_yt_dlp():
    """Instala yt-dlp en el sistema actual"""
    sistema = platform.system()
    
    # Verificar si ya está instalado
    instalado, version_actual = verificar_yt_dlp()
    
    if instalado:
        print(f"\n📅 Comprobando actualizaciones (cada {CHECK_UPDATE_DAYS} días)...")
        return actualizar_yt_dlp()
    
    # Si no está instalado, preguntar
    if not preguntar_instalacion("yt-dlp"):
        print("❌ Instalación cancelada por el usuario")
        return False
    
    # Proceder con instalación
    print(f"\n📥 Instalando yt-dlp en {sistema}...")
    
    if sistema == "Linux":
        try:
            print("   Intentando con apt...")
            subprocess.run(['sudo', 'apt', 'update'], check=True)
            subprocess.run(['sudo', 'apt', 'install', '-y', 'yt-dlp'], check=True)
            print("✅ Instalación completada (apt)")
        except:
            print("   Falló apt, intentando con pip...")
            try:
                subprocess.run([sys.executable, '-m', 'pip', 'install', 'yt-dlp'], check=True)
                print("✅ Instalación completada (pip)")
            except Exception as e:
                print(f"❌ Error en la instalación: {e}")
                return False
    
    elif sistema == "Windows":
        # Intentar con winget primero
        if verificar_winget():
            try:
                print("   Intentando con winget...")
                subprocess.run(['winget', 'install', 'yt-dlp', '--accept-package-agreements'], 
                             check=True)
                print("✅ Instalación completada (winget)")
            except:
                print("   Falló winget, intentando con pip...")
                try:
                    subprocess.run([sys.executable, '-m', 'pip', 'install', 'yt-dlp'], check=True)
                    print("✅ Instalación completada (pip)")
                except Exception as e:
                    print(f"❌ Error en la instalación: {e}")
                    return False
        else:
            # Usar pip directamente
            try:
                print("   Usando pip...")
                subprocess.run([sys.executable, '-m', 'pip', 'install', 'yt-dlp'], check=True)
                print("✅ Instalación completada (pip)")
            except Exception as e:
                print(f"❌ Error en la instalación: {e}")
                return False
    
    else:
        print(f"❌ Sistema no soportado: {sistema}")
        return False
    
    # Verificar instalación
    return verificar_yt_dlp()[0]

def main():
    """Función principal"""
    print("=" * 60)
    print("🔄 INSTALADOR/ACTUALIZADOR DE YT-DLP Y FFMPEG")
    print("=" * 60)
    print(f"📅 Auto-actualización cada {CHECK_UPDATE_DAYS} días")
    print("💻 Soporte: Linux (apt/pip) y Windows (winget/pip)")
    print("-" * 60)
    
    # Auto-ejecutar con sudo si es necesario (solo Linux)
    if platform.system() == "Linux":
        verificar_y_auto_sudo()
    
    # Verificar/Instalar ffmpeg
    print("\n🔍 VERIFICANDO FFMPEG")
    print("-" * 40)
    ffmpeg_ok, version_ff = verificar_ffmpeg()
    
    if not ffmpeg_ok:
        if preguntar_instalacion("ffmpeg"):
            instalar_ffmpeg()
        else:
            print("⚠️  Continuando sin ffmpeg (algunas funciones pueden no estar disponibles)")
    else:
        # Preguntar si quiere actualizar ffmpeg
        if debe_actualizar() and preguntar_instalacion("actualizaciones de ffmpeg"):
            actualizar_ffmpeg()
    
    # Verificar/Instalar yt-dlp
    print("\n🔍 VERIFICANDO YT-DLP")
    print("-" * 40)
    instalar_yt_dlp()
    
    # Resumen final
    print("\n" + "=" * 60)
    print("📊 RESUMEN FINAL")
    print("=" * 60)
    
    # Verificar estado final
    ffmpeg_ok, version_ff = verificar_ffmpeg()
    yt_dlp_ok, version_yt = verificar_yt_dlp()
    
    if ffmpeg_ok:
        print("✅ FFMPEG: Instalado correctamente")
    else:
        print("⚠️ FFMPEG: No instalado")
    
    if yt_dlp_ok:
        print("✅ YT-DLP: Instalado correctamente")
    else:
        print("⚠️ YT-DLP: No instalado")
    
    print("\n" + "=" * 60)
    print("📝 COMANDOS ÚTILES:")
    print("=" * 60)
    print("📥 Descargar audio MP3:")
    print("   yt-dlp -x --audio-format mp3 URL")
    print("\n🎬 Descargar video:")
    print("   yt-dlp -f best URL")
    print("\n🔄 Actualizar manualmente:")
    print("   yt-dlp -U")
    print("\n📋 Ver versiones:")
    print("   yt-dlp --version")
    print("   ffmpeg -version")
    print("\n📝 Ejemplo completo:")
    print("   yt-dlp -x --audio-format mp3 https://youtu.be/...")
    
    # Guardar última comprobación
    guardar_ultima_actualizacion()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n❌ Instalación cancelada por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        sys.exit(1)