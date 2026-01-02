#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de encriptación para credenciales de servidores
"""

import json
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import os


class EncryptionManager:
    """Maneja la encriptación y desencriptación de credenciales"""
    
    def __init__(self, password: str = None):
        """
        Inicializa el gestor de encriptación
        
        Args:
            password: Contraseña maestra para encriptar/desencriptar
        """
        self.password = password
        self.fernet = None
        if password:
            self.fernet = self._generar_fernet(password)
    
    def _generar_fernet(self, password: str) -> Fernet:
        """Genera una instancia de Fernet desde una contraseña"""
        # Usar un salt fijo para que la misma contraseña genere la misma clave
        # En producción, considera usar un salt único almacenado de forma segura
        salt = b'backup_mysql_salt_2026'
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return Fernet(key)
    
    def generar_clave(self) -> str:
        """Genera una nueva clave de encriptación"""
        return Fernet.generate_key().decode()
    
    def encriptar_texto(self, texto: str) -> str:
        """Encripta un texto"""
        if not self.fernet:
            raise ValueError("No se ha configurado una contraseña")
        
        return self.fernet.encrypt(texto.encode()).decode()
    
    def desencriptar_texto(self, texto_encriptado: str) -> str:
        """Desencripta un texto"""
        if not self.fernet:
            raise ValueError("No se ha configurado una contraseña")
        
        return self.fernet.decrypt(texto_encriptado.encode()).decode()
    
    def encriptar_configuracion(self, config: dict) -> dict:
        """Encripta los campos sensibles de una configuración"""
        config_encriptada = config.copy()
        
        # Campos a encriptar
        campos_sensibles = ['password', 'user']
        
        for campo in campos_sensibles:
            if campo in config_encriptada and config_encriptada[campo]:
                config_encriptada[campo] = self.encriptar_texto(config_encriptada[campo])
        
        config_encriptada['encrypted'] = True
        return config_encriptada
    
    def desencriptar_configuracion(self, config: dict) -> dict:
        """Desencripta los campos sensibles de una configuración"""
        if not config.get('encrypted', False):
            return config
        
        config_desencriptada = config.copy()
        
        # Campos a desencriptar
        campos_sensibles = ['password', 'user']
        
        for campo in campos_sensibles:
            if campo in config_desencriptada and config_desencriptada[campo]:
                try:
                    config_desencriptada[campo] = self.desencriptar_texto(config_desencriptada[campo])
                except Exception as e:
                    print(f"Error desencriptando {campo}: {e}")
                    config_desencriptada[campo] = ""
        
        config_desencriptada['encrypted'] = False
        return config_desencriptada
    
    def guardar_configuracion(self, archivo: str, servidores: list, password: str = None):
        """
        Guarda la configuración de servidores encriptada
        
        Args:
            archivo: Ruta del archivo JSON
            servidores: Lista de configuraciones de servidores
            password: Contraseña para encriptar (usa la del objeto si no se proporciona)
        """
        if password:
            self.password = password
            self.fernet = self._generar_fernet(password)
        
        if not self.fernet:
            raise ValueError("No se ha configurado una contraseña")
        
        # Encriptar cada servidor
        servidores_encriptados = []
        for servidor in servidores:
            servidores_encriptados.append(self.encriptar_configuracion(servidor))
        
        # Guardar en archivo
        with open(archivo, 'w', encoding='utf-8') as f:
            json.dump(servidores_encriptados, f, indent=2)
    
    def cargar_configuracion(self, archivo: str, password: str = None) -> list:
        """
        Carga la configuración de servidores y la desencripta
        
        Args:
            archivo: Ruta del archivo JSON
            password: Contraseña para desencriptar (usa la del objeto si no se proporciona)
            
        Returns:
            Lista de configuraciones de servidores desencriptadas
        """
        if password:
            self.password = password
            self.fernet = self._generar_fernet(password)
        
        if not self.fernet:
            raise ValueError("No se ha configurado una contraseña")
        
        # Cargar desde archivo
        if not os.path.exists(archivo):
            return []
        
        with open(archivo, 'r', encoding='utf-8') as f:
            servidores_encriptados = json.load(f)
        
        # Desencriptar cada servidor
        servidores = []
        for servidor in servidores_encriptados:
            servidores.append(self.desencriptar_configuracion(servidor))
        
        return servidores


def crear_configuracion_ejemplo():
    """Crea un archivo de configuración de ejemplo"""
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
        }
    ]
    
    # Pedir contraseña
    password = input("Ingresa una contraseña maestra para encriptar las credenciales: ")
    
    em = EncryptionManager(password)
    em.guardar_configuracion("servidores.json", servidores)
    
    print("✓ Archivo de configuración creado: servidores.json")
    print("✓ Las credenciales han sido encriptadas")


if __name__ == "__main__":
    crear_configuracion_ejemplo()
