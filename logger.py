#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de logging para respaldos MySQL
"""

import os
import logging
from datetime import datetime
from pathlib import Path


class BackupLogger:
    """Maneja el registro de eventos y errores de respaldos"""
    
    def __init__(self, log_dir="logs"):
        """
        Inicializa el logger
        
        Args:
            log_dir: Directorio donde se guardarán los logs
        """
        self.log_dir = log_dir
        self.create_log_directory()
        
        # Logger para errores
        self.error_logger = self._setup_logger('backup_errors', 'errors.log', logging.ERROR)
        
        # Logger para información general
        self.info_logger = self._setup_logger('backup_info', 'backup_info.log', logging.INFO)
    
    def create_log_directory(self):
        """Crea el directorio de logs si no existe"""
        if not os.path.exists(self.log_dir):
            os.makedirs(self.log_dir)
    
    def _setup_logger(self, name, filename, level):
        """Configura un logger específico"""
        logger = logging.getLogger(name)
        logger.setLevel(level)
        
        # Evitar duplicación de handlers
        if logger.handlers:
            return logger
        
        # Handler para archivo
        log_path = os.path.join(self.log_dir, filename)
        file_handler = logging.FileHandler(log_path, encoding='utf-8')
        file_handler.setLevel(level)
        
        # Formato del log
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        
        return logger
    
    def log_error(self, server_name, error_type, error_message, details=None):
        """
        Registra un error de respaldo
        
        Args:
            server_name: Nombre del servidor
            error_type: Tipo de error (mysqldump, compression, connection, etc)
            error_message: Mensaje de error
            details: Detalles adicionales del error
        """
        log_entry = f"[{server_name}] {error_type}: {error_message}"
        
        if details:
            log_entry += f" | Detalles: {details}"
        
        self.error_logger.error(log_entry)
        
        # También crear un log individual por servidor y fecha
        self._log_to_server_file(server_name, 'ERROR', log_entry)
    
    def log_success(self, server_name, message, file_size=None):
        """
        Registra un respaldo exitoso
        
        Args:
            server_name: Nombre del servidor
            message: Mensaje de éxito
            file_size: Tamaño del archivo generado
        """
        log_entry = f"[{server_name}] ÉXITO: {message}"
        
        if file_size:
            log_entry += f" | Tamaño: {file_size}"
        
        self.info_logger.info(log_entry)
        self._log_to_server_file(server_name, 'SUCCESS', log_entry)
    
    def log_warning(self, server_name, message):
        """
        Registra una advertencia
        
        Args:
            server_name: Nombre del servidor
            message: Mensaje de advertencia
        """
        log_entry = f"[{server_name}] ADVERTENCIA: {message}"
        self.info_logger.warning(log_entry)
        self._log_to_server_file(server_name, 'WARNING', log_entry)
    
    def log_info(self, server_name, message):
        """
        Registra información general
        
        Args:
            server_name: Nombre del servidor
            message: Mensaje informativo
        """
        log_entry = f"[{server_name}] INFO: {message}"
        self.info_logger.info(log_entry)
    
    def _log_to_server_file(self, server_name, level, message):
        """Crea un log individual por servidor"""
        # Limpiar nombre del servidor para usarlo como nombre de archivo
        safe_name = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in server_name)
        safe_name = safe_name.replace(' ', '_')
        
        # Crear directorio de servidor si no existe
        server_dir = os.path.join(self.log_dir, safe_name)
        if not os.path.exists(server_dir):
            os.makedirs(server_dir)
        
        # Archivo de log por mes
        now = datetime.now()
        log_filename = f"{now.strftime('%Y-%m')}.log"
        log_path = os.path.join(server_dir, log_filename)
        
        # Escribir en el archivo
        with open(log_path, 'a', encoding='utf-8') as f:
            timestamp = now.strftime('%Y-%m-%d %H:%M:%S')
            f.write(f"{timestamp} | {level} | {message}\n")
    
    def get_recent_errors(self, limit=10):
        """
        Obtiene los errores más recientes
        
        Args:
            limit: Número máximo de errores a retornar
            
        Returns:
            Lista de líneas de error
        """
        error_log = os.path.join(self.log_dir, 'errors.log')
        
        if not os.path.exists(error_log):
            return []
        
        try:
            with open(error_log, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                return lines[-limit:] if len(lines) > limit else lines
        except Exception as e:
            return [f"Error al leer logs: {e}"]
    
    def get_server_history(self, server_name, limit=20):
        """
        Obtiene el historial de un servidor específico
        
        Args:
            server_name: Nombre del servidor
            limit: Número máximo de entradas a retornar
            
        Returns:
            Lista de líneas del historial
        """
        safe_name = "".join(c if c.isalnum() or c in (' ', '_') else '_' for c in server_name)
        safe_name = safe_name.replace(' ', '_')
        
        server_dir = os.path.join(self.log_dir, safe_name)
        
        if not os.path.exists(server_dir):
            return []
        
        # Buscar el archivo más reciente
        log_files = sorted([f for f in os.listdir(server_dir) if f.endswith('.log')], reverse=True)
        
        if not log_files:
            return []
        
        log_path = os.path.join(server_dir, log_files[0])
        
        try:
            with open(log_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                return lines[-limit:] if len(lines) > limit else lines
        except Exception as e:
            return [f"Error al leer historial: {e}"]


# Instancia global del logger
backup_logger = BackupLogger()
