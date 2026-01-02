#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de respaldo automático de MySQL remoto con compresión 7z
Ejecutar desde equipo local para hacer backup de servidor remoto
"""

import os
import subprocess
from datetime import datetime
import shutil
import sys

# ==================== CONFIGURACIÓN ====================
# Configuración del servidor MySQL remoto
MYSQL_CONFIG = {
    'host': 'localhost',  # IP o dominio del servidor MySQL
    'port': 3306,
    'user': 'root',
    'password': '',
    #'password': '@Mvr113947',
    'databases': '--all-databases',  # o especifica: 'nombre_bd1 nombre_bd2'
}

# Rutas de archivos
BACKUP_DIR = r'C:\scvresp'  # Directorio donde se guardarán los respaldos
MYSQLDUMP_PATH = r'C:\laragon\bin\mysql\mysql-8.0.30-winx64\bin\mysqldump.exe'  # Ruta local de mysqldump
SEVEN_ZIP_PATH = r'C:\Program Files\7-Zip\7z.exe'  # Ruta de 7-Zip

# Configuración de retención (opcional)
DELETE_SQL_AFTER_COMPRESS = True  # Eliminar .sql después de comprimir
KEEP_BACKUPS_DAYS = 30  # Días de respaldos a conservar (0 = conservar todos)

# =======================================================


def verificar_requisitos():
    """Verifica que existan las herramientas necesarias"""
    errores = []
    
    if not os.path.exists(MYSQLDUMP_PATH):
        errores.append(f"No se encuentra mysqldump en: {MYSQLDUMP_PATH}")
    
    if not os.path.exists(SEVEN_ZIP_PATH):
        errores.append(f"No se encuentra 7-Zip en: {SEVEN_ZIP_PATH}")
    
    if errores:
        print("❌ ERRORES DE CONFIGURACIÓN:")
        for error in errores:
            print(f"  - {error}")
        return False
    
    return True


def crear_directorio_backup():
    """Crea el directorio de respaldos si no existe"""
    if not os.path.exists(BACKUP_DIR):
        try:
            os.makedirs(BACKUP_DIR)
            print(f"✓ Directorio creado: {BACKUP_DIR}")
        except Exception as e:
            print(f"❌ Error al crear directorio {BACKUP_DIR}: {e}")
            return False
    return True


def generar_nombre_archivo():
    """Genera nombre de archivo con fecha y hora"""
    ahora = datetime.now()
    # Formato: YYYYMMDD_HHMM
    fecha_hora = ahora.strftime("%Y%m%d_%H%M")
    return fecha_hora


def ejecutar_mysqldump(nombre_base):
    """Ejecuta mysqldump para crear el respaldo"""
    archivo_sql = os.path.join(BACKUP_DIR, f"{nombre_base}.sql")
    
    # Construir comando mysqldump
    cmd = [
        MYSQLDUMP_PATH,
        f"--host={MYSQL_CONFIG['host']}",
        f"--port={MYSQL_CONFIG['port']}",
        f"--user={MYSQL_CONFIG['user']}",
        f"--password={MYSQL_CONFIG['password']}",
    ]
    
    # Agregar bases de datos
    if MYSQL_CONFIG['databases'] == '--all-databases':
        cmd.append('--all-databases')
    else:
        cmd.append('--databases')
        cmd.extend(MYSQL_CONFIG['databases'].split())
    
    # Opciones adicionales recomendadas
    cmd.extend([
        '--single-transaction',  # Consistencia sin bloquear tablas
        '--quick',  # Para bases grandes
        '--lock-tables=false',  # No bloquear tablas
    ])
    
    print(f"📦 Iniciando respaldo de MySQL desde {MYSQL_CONFIG['host']}...")
    
    try:
        with open(archivo_sql, 'w', encoding='utf-8') as f:
            resultado = subprocess.run(
                cmd,
                stdout=f,
                stderr=subprocess.PIPE,
                text=True
            )
        
        if resultado.returncode != 0:
            print(f"❌ Error en mysqldump: {resultado.stderr}")
            if os.path.exists(archivo_sql):
                os.remove(archivo_sql)
            return None
        
        tamaño_mb = os.path.getsize(archivo_sql) / (1024 * 1024)
        print(f"✓ Respaldo SQL creado: {archivo_sql} ({tamaño_mb:.2f} MB)")
        return archivo_sql
        
    except Exception as e:
        print(f"❌ Error al ejecutar mysqldump: {e}")
        if os.path.exists(archivo_sql):
            os.remove(archivo_sql)
        return None


def comprimir_7z(archivo_sql):
    """Comprime el archivo SQL con 7-Zip"""
    archivo_7z = archivo_sql.replace('.sql', '.7z')
    
    print(f"🗜️  Comprimiendo con 7-Zip...")
    
    # Comando 7z: a = añadir, -mx9 = máxima compresión
    cmd = [
        SEVEN_ZIP_PATH,
        'a',  # Añadir a archivo
        '-mx9',  # Máxima compresión
        '-t7z',  # Formato 7z
        archivo_7z,
        archivo_sql
    ]
    
    try:
        resultado = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        if resultado.returncode != 0:
            print(f"❌ Error al comprimir: {resultado.stderr}")
            return None
        
        if os.path.exists(archivo_7z):
            tamaño_original = os.path.getsize(archivo_sql) / (1024 * 1024)
            tamaño_comprimido = os.path.getsize(archivo_7z) / (1024 * 1024)
            ratio = (1 - tamaño_comprimido / tamaño_original) * 100
            
            print(f"✓ Archivo comprimido: {archivo_7z}")
            print(f"  Tamaño original: {tamaño_original:.2f} MB")
            print(f"  Tamaño comprimido: {tamaño_comprimido:.2f} MB")
            print(f"  Compresión: {ratio:.1f}%")
            
            return archivo_7z
        else:
            print("❌ No se generó el archivo comprimido")
            return None
            
    except Exception as e:
        print(f"❌ Error al comprimir: {e}")
        return None


def limpiar_respaldos_antiguos():
    """Elimina respaldos antiguos según configuración"""
    if KEEP_BACKUPS_DAYS <= 0:
        return
    
    print(f"🧹 Limpiando respaldos antiguos (>{KEEP_BACKUPS_DAYS} días)...")
    
    try:
        ahora = datetime.now()
        archivos_eliminados = 0
        
        for archivo in os.listdir(BACKUP_DIR):
            if archivo.endswith('.7z') or archivo.endswith('.sql'):
                ruta_completa = os.path.join(BACKUP_DIR, archivo)
                fecha_archivo = datetime.fromtimestamp(os.path.getmtime(ruta_completa))
                dias_antiguedad = (ahora - fecha_archivo).days
                
                if dias_antiguedad > KEEP_BACKUPS_DAYS:
                    os.remove(ruta_completa)
                    archivos_eliminados += 1
                    print(f"  - Eliminado: {archivo} ({dias_antiguedad} días)")
        
        if archivos_eliminados > 0:
            print(f"✓ {archivos_eliminados} archivo(s) antiguo(s) eliminado(s)")
        else:
            print("✓ No hay archivos antiguos para eliminar")
            
    except Exception as e:
        print(f"⚠️  Error al limpiar archivos antiguos: {e}")


def hacer_respaldo():
    """Función principal que ejecuta el respaldo completo"""
    print("=" * 60)
    print("  RESPALDO AUTOMÁTICO DE MYSQL REMOTO")
    print("=" * 60)
    print(f"Fecha/Hora: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Servidor: {MYSQL_CONFIG['host']}:{MYSQL_CONFIG['port']}")
    print(f"Usuario: {MYSQL_CONFIG['user']}")
    print("=" * 60)
    
    # Verificar requisitos
    if not verificar_requisitos():
        return False
    
    # Crear directorio si no existe
    if not crear_directorio_backup():
        return False
    
    # Generar nombre de archivo
    nombre_base = generar_nombre_archivo()
    
    # Ejecutar mysqldump
    archivo_sql = ejecutar_mysqldump(nombre_base)
    if not archivo_sql:
        return False
    
    # Comprimir con 7z
    archivo_7z = comprimir_7z(archivo_sql)
    if not archivo_7z:
        return False
    
    # Eliminar SQL si está configurado
    if DELETE_SQL_AFTER_COMPRESS and os.path.exists(archivo_sql):
        os.remove(archivo_sql)
        print(f"✓ Archivo SQL eliminado (compresión completada)")
    
    # Limpiar respaldos antiguos
    limpiar_respaldos_antiguos()
    
    print("=" * 60)
    print("✅ RESPALDO COMPLETADO EXITOSAMENTE")
    print("=" * 60)
    
    return True


if __name__ == "__main__":
    try:
        exito = hacer_respaldo()
        sys.exit(0 if exito else 1)
    except KeyboardInterrupt:
        print("\n⚠️  Respaldo cancelado por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
