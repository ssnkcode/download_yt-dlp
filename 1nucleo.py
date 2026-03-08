#!/usr/bin/env python3
"""
NÚCLEO PRINCIPAL - Gestor de yt-dlp
Importa y gestiona los módulos:
- 2Auto-actualización_inteligente.py (Instalación/Actualización)
- 3solo_mp3.py (Descarga de audio)
"""

import os
import sys
import importlib.util
import subprocess

# ===== CONFIGURACIÓN =====
NOMBRE_MODULO1 = "2Auto-actualización_inteligente.py"
NOMBRE_MODULO2 = "3solo_mp3.py"
# ========================

def verificar_modulo(nombre_archivo):
    """Verifica si un módulo existe y se puede importar"""
    ruta = os.path.join(os.path.dirname(__file__), nombre_archivo)
    
    if not os.path.exists(ruta):
        print(f"❌ ERROR: No se encuentra el módulo '{nombre_archivo}'")
        print(f"   Buscado en: {ruta}")
        return False
    
    try:
        # Intentar importar el módulo para verificar que sea válido
        spec = importlib.util.spec_from_file_location(
            nombre_archivo.replace('.py', ''), 
            ruta
        )
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        return True
    except Exception as e:
        print(f"❌ ERROR: El módulo '{nombre_archivo}' no se puede cargar:")
        print(f"   {e}")
        return False

def importar_modulo(nombre_archivo):
    """Importa un módulo desde un archivo .py"""
    try:
        ruta = os.path.join(os.path.dirname(__file__), nombre_archivo)
        nombre_modulo = nombre_archivo.replace('.py', '')
        
        spec = importlib.util.spec_from_file_location(nombre_modulo, ruta)
        modulo = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(modulo)
        
        return modulo
    except Exception as e:
        print(f"❌ Error al importar {nombre_archivo}: {e}")
        return None

def verificar_yt_dlp_instalado():
    """Verifica si yt-dlp está instalado en el sistema"""
    try:
        resultado = subprocess.run(['yt-dlp', '--version'], 
                                 capture_output=True, text=True)
        if resultado.returncode == 0:
            return True, resultado.stdout.strip()
        return False, None
    except:
        return False, None

def mostrar_banner():
    """Muestra un banner bonito al inicio"""
    print("\n" + "=" * 60)
    print("🎵  GESTOR DE YT-DLP - NÚCLEO PRINCIPAL  🎵")
    print("=" * 60)
    
    # Verificar estado de yt-dlp
    instalado, version = verificar_yt_dlp_instalado()
    if instalado:
        print(f"✅ yt-dlp instalado (versión {version})")
    else:
        print("⚠️  yt-dlp NO está instalado")
    print("=" * 60 + "\n")

def mostrar_menu():
    """Muestra el menú principal"""
    print("📋 MENÚ PRINCIPAL:")
    print("-" * 40)
    print("1️⃣  🔄 Instalar/Actualizar yt-dlp")
    print("   → Ejecuta: 2Auto-actualización_inteligente.py")
    print()
    print("2️⃣  🎵 Descargar audio MP3")
    print("   → Ejecuta: 3solo_mp3.py")
    print()
    print("3️⃣  ❌ Salir")
    print("-" * 40)

def ejecutar_modulo_actualizacion(modulo):
    """Ejecuta el módulo de actualización"""
    print("\n" + "=" * 60)
    print("🔄 EJECUTANDO: 2Auto-actualización_inteligente.py")
    print("=" * 60 + "\n")
    
    try:
        # Buscar la función main o ejecutar el módulo directamente
        if hasattr(modulo, 'main'):
            modulo.main()
        elif hasattr(modulo, 'instalar_yt_dlp'):
            modulo.instalar_yt_dlp()
        else:
            # Si no tiene función main, ejecutamos como script
            ruta = os.path.join(os.path.dirname(__file__), NOMBRE_MODULO1)
            subprocess.run([sys.executable, ruta])
    except Exception as e:
        print(f"❌ Error al ejecutar el módulo: {e}")
        input("\nPresiona Enter para continuar...")

def ejecutar_modulo_descarga(modulo):
    """Ejecuta el módulo de descarga"""
    print("\n" + "=" * 60)
    print("🎵 EJECUTANDO: 3solo_mp3.py")
    print("=" * 60 + "\n")
    
    try:
        # Verificar que yt-dlp esté instalado antes de descargar
        instalado, version = verificar_yt_dlp_instalado()
        if not instalado:
            print("⚠️  yt-dlp NO está instalado.")
            print("   Primero debes instalarlo (opción 1 del menú).")
            input("\nPresiona Enter para continuar...")
            return
        
        # Buscar la función main o descargar_audio
        if hasattr(modulo, 'main'):
            modulo.main()
        elif hasattr(modulo, 'descargar_audio'):
            modulo.descargar_audio()
        else:
            # Si no tiene función main, ejecutamos como script
            ruta = os.path.join(os.path.dirname(__file__), NOMBRE_MODULO2)
            subprocess.run([sys.executable, ruta])
    except Exception as e:
        print(f"❌ Error al ejecutar el módulo: {e}")
        input("\nPresiona Enter para continuar...")

def main():
    """Función principal del núcleo"""
    
    # Mostrar banner de bienvenida
    mostrar_banner()
    
    # Verificar que los módulos existan
    print("🔍 Verificando módulos necesarios...")
    modulo1_ok = verificar_modulo(NOMBRE_MODULO1)
    modulo2_ok = verificar_modulo(NOMBRE_MODULO2)
    
    if not modulo1_ok or not modulo2_ok:
        print("\n❌ No se pueden cargar todos los módulos necesarios.")
        print("   Asegúrate de que los siguientes archivos existen:")
        print(f"   - {NOMBRE_MODULO1}")
        print(f"   - {NOMBRE_MODULO2}")
        print(f"\n   📁 Directorio actual: {os.path.dirname(__file__)}")
        sys.exit(1)
    
    print("✅ Todos los módulos encontrados correctamente\n")
    
    # Importar módulos
    modulo_actualizacion = importar_modulo(NOMBRE_MODULO1)
    modulo_descarga = importar_modulo(NOMBRE_MODULO2)
    
    if not modulo_actualizacion or not modulo_descarga:
        print("❌ Error al importar los módulos")
        sys.exit(1)
    
    # Bucle principal del menú
    while True:
        mostrar_menu()
        opcion = input("👉 Elige una opción (1-3): ").strip()
        
        if opcion == "1":
            # Ejecutar módulo de actualización
            ejecutar_modulo_actualizacion(modulo_actualizacion)
        
        elif opcion == "2":
            # Ejecutar módulo de descarga
            ejecutar_modulo_descarga(modulo_descarga)
        
        elif opcion == "3":
            print("\n👋 ¡Hasta luego!")
            print("=" * 60 + "\n")
            break
        
        else:
            print("\n❌ Opción no válida. Por favor elige 1, 2 o 3.")
            input("Presiona Enter para continuar...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Programa interrumpido por el usuario. ¡Hasta luego!")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        sys.exit(1)