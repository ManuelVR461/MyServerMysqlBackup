#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para crear el archivo de configuración inicial de servidores
"""

from encryption_manager import EncryptionManager
import json


def crear_configuracion_inicial():
    """Crea el archivo servidores.json con configuración de ejemplo"""
    
    print("=" * 60)
    print("  CREAR CONFIGURACIÓN DE SERVIDORES")
    print("=" * 60)
    print()
    
    # Configuraciones de ejemplo
    servidores = [
        {
            "name": "Servidor Producción",
            "host": "192.168.1.100",
            "port": 3306,
            "user": "root",
            "password": "password123",
            "databases": "--all-databases",
            "backup_dir": "C:\\scvresp\\produccion",
            "mysqldump_path": "C:\\laragon\\bin\\mysql\\mysql-8.0.30-winx64\\bin\\mysqldump.exe",
            "seven_zip_path": "C:\\Program Files\\7-Zip\\7z.exe",
            "delete_sql_after_compress": True,
            "keep_backups_days": 30,
            "enabled": True
        },
        {
            "name": "Servidor Desarrollo",
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": "",
            "databases": "--all-databases",
            "backup_dir": "C:\\scvresp\\desarrollo",
            "mysqldump_path": "C:\\laragon\\bin\\mysql\\mysql-8.0.30-winx64\\bin\\mysqldump.exe",
            "seven_zip_path": "C:\\Program Files\\7-Zip\\7z.exe",
            "delete_sql_after_compress": True,
            "keep_backups_days": 7,
            "enabled": True
        },
        {
            "name": "Servidor Remoto AWS",
            "host": "db.example.com",
            "port": 3306,
            "user": "admin",
            "password": "admin_password",
            "databases": "database1 database2",  # Bases específicas
            "backup_dir": "C:\\scvresp\\aws",
            "mysqldump_path": "C:\\laragon\\bin\\mysql\\mysql-8.0.30-winx64\\bin\\mysqldump.exe",
            "seven_zip_path": "C:\\Program Files\\7-Zip\\7z.exe",
            "delete_sql_after_compress": True,
            "keep_backups_days": 60,
            "enabled": False  # Deshabilitado por defecto
        }
    ]
    
    print("Se crearán los siguientes servidores:")
    for i, servidor in enumerate(servidores, 1):
        print(f"\n{i}. {servidor['name']}")
        print(f"   Host: {servidor['host']}:{servidor['port']}")
        print(f"   Usuario: {servidor['user']}")
        print(f"   Directorio: {servidor['backup_dir']}")
        print(f"   Habilitado: {'Sí' if servidor['enabled'] else 'No'}")
    
    print("\n" + "=" * 60)
    print("⚠️  IMPORTANTE:")
    print("   Las credenciales serán encriptadas con una contraseña maestra.")
    print("   ¡Recuerda esta contraseña! La necesitarás para usar la aplicación.")
    print("=" * 60)
    print()
    
    # Solicitar contraseña
    password = input("Ingresa una contraseña maestra para encriptar: ")
    
    if not password:
        print("\n❌ Contraseña vacía. Abortando.")
        return
    
    password_confirm = input("Confirma la contraseña: ")
    
    if password != password_confirm:
        print("\n❌ Las contraseñas no coinciden. Abortando.")
        return
    
    # Encriptar y guardar
    try:
        em = EncryptionManager(password)
        em.guardar_configuracion("servidores.json", servidores)
        
        print("\n" + "=" * 60)
        print("✅ CONFIGURACIÓN CREADA EXITOSAMENTE")
        print("=" * 60)
        print(f"\nArchivo creado: servidores.json")
        print(f"Servidores configurados: {len(servidores)}")
        print(f"Credenciales: Encriptadas ✓")
        print("\nAhora puedes ejecutar:")
        print("  python backup_manager.py")
        print("\nY usar la contraseña que acabas de crear.")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ Error al crear configuración: {e}")


if __name__ == "__main__":
    crear_configuracion_inicial()
