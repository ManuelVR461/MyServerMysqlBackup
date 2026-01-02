#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Gestor de respaldos MySQL con interfaz gráfica moderna
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import threading
import json
import os
import subprocess
from datetime import datetime, time
from pathlib import Path
from encryption_manager import EncryptionManager
from logger import backup_logger
from scheduled_tasks_window import ScheduledTasksWindow
import schedule
import time as time_module


class ServerFormDialog(ctk.CTkToplevel):
    """Diálogo para agregar o editar un servidor"""
    
    def __init__(self, parent, server_config=None, title="Agregar Servidor"):
        super().__init__(parent)
        
        self.title(title)
        self.geometry("600x750")
        self.resizable(False, False)
        
        # Hacer modal
        self.transient(parent)
        self.grab_set()
        
        self.result = None
        self.server_config = server_config or {}
        
        # Centrar en pantalla
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.winfo_screenheight() // 2) - (750 // 2)
        self.geometry(f"+{x}+{y}")
        
        self.create_form()
        
    def create_form(self):
        """Crea el formulario"""
        # Frame principal con scroll
        main_frame = ctk.CTkScrollableFrame(self, label_text="Configuración del Servidor")
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Nombre del servidor
        ctk.CTkLabel(main_frame, text="Nombre del Servidor:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        self.name_entry = ctk.CTkEntry(main_frame, placeholder_text="Ej: Servidor Producción")
        self.name_entry.pack(fill="x", pady=(5, 10))
        self.name_entry.insert(0, self.server_config.get('name', ''))
        
        # Host
        ctk.CTkLabel(main_frame, text="Host (IP o Dominio):", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        self.host_entry = ctk.CTkEntry(main_frame, placeholder_text="Ej: 192.168.1.100 o localhost")
        self.host_entry.pack(fill="x", pady=(5, 10))
        self.host_entry.insert(0, self.server_config.get('host', 'localhost'))
        
        # Puerto
        ctk.CTkLabel(main_frame, text="Puerto:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        self.port_entry = ctk.CTkEntry(main_frame, placeholder_text="3306")
        self.port_entry.pack(fill="x", pady=(5, 10))
        self.port_entry.insert(0, str(self.server_config.get('port', 3306)))
        
        # Usuario
        ctk.CTkLabel(main_frame, text="Usuario MySQL:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        self.user_entry = ctk.CTkEntry(main_frame, placeholder_text="root")
        self.user_entry.pack(fill="x", pady=(5, 10))
        self.user_entry.insert(0, self.server_config.get('user', 'root'))
        
        # Contraseña
        ctk.CTkLabel(main_frame, text="Contraseña MySQL:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        self.password_entry = ctk.CTkEntry(main_frame, placeholder_text="Contraseña", show="*")
        self.password_entry.pack(fill="x", pady=(5, 10))
        self.password_entry.insert(0, self.server_config.get('password', ''))
        
        # Bases de datos
        ctk.CTkLabel(main_frame, text="Bases de Datos:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        ctk.CTkLabel(main_frame, text="(--all-databases para todas, o 'db1 db2' para específicas)", 
                     text_color="gray", font=ctk.CTkFont(size=10)).pack(anchor="w")
        self.databases_entry = ctk.CTkEntry(main_frame, placeholder_text="--all-databases")
        self.databases_entry.pack(fill="x", pady=(5, 10))
        self.databases_entry.insert(0, self.server_config.get('databases', '--all-databases'))
        
        # Directorio de respaldo
        ctk.CTkLabel(main_frame, text="Directorio de Respaldo:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        dir_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        dir_frame.pack(fill="x", pady=(5, 10))
        self.backup_dir_entry = ctk.CTkEntry(dir_frame, placeholder_text="C:\\scvresp\\servidor")
        self.backup_dir_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.backup_dir_entry.insert(0, self.server_config.get('backup_dir', 'C:\\scvresp'))
        ctk.CTkButton(dir_frame, text="📁", width=40, command=self.browse_backup_dir).pack(side="right")
        
        # Ruta mysqldump
        ctk.CTkLabel(main_frame, text="Ruta de mysqldump.exe:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        mysqldump_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        mysqldump_frame.pack(fill="x", pady=(5, 10))
        self.mysqldump_entry = ctk.CTkEntry(mysqldump_frame, placeholder_text="C:\\ruta\\mysqldump.exe")
        self.mysqldump_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.mysqldump_entry.insert(0, self.server_config.get('mysqldump_path', 
                                     'C:\\laragon\\bin\\mysql\\mysql-8.0.30-winx64\\bin\\mysqldump.exe'))
        ctk.CTkButton(mysqldump_frame, text="📁", width=40, command=self.browse_mysqldump).pack(side="right")
        
        # Ruta 7-Zip
        ctk.CTkLabel(main_frame, text="Ruta de 7z.exe:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        sevenzip_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        sevenzip_frame.pack(fill="x", pady=(5, 10))
        self.sevenzip_entry = ctk.CTkEntry(sevenzip_frame, placeholder_text="C:\\Program Files\\7-Zip\\7z.exe")
        self.sevenzip_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))
        self.sevenzip_entry.insert(0, self.server_config.get('seven_zip_path', 
                                   'C:\\Program Files\\7-Zip\\7z.exe'))
        ctk.CTkButton(sevenzip_frame, text="📁", width=40, command=self.browse_7zip).pack(side="right")
        
        # Eliminar SQL después de comprimir
        self.delete_sql_var = ctk.BooleanVar(value=self.server_config.get('delete_sql_after_compress', True))
        ctk.CTkCheckBox(main_frame, text="Eliminar archivo .sql después de comprimir", 
                       variable=self.delete_sql_var).pack(anchor="w", pady=(10, 5))
        
        # Días de retención
        ctk.CTkLabel(main_frame, text="Días de Retención (0 = conservar todos):", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        self.keep_days_entry = ctk.CTkEntry(main_frame, placeholder_text="30")
        self.keep_days_entry.pack(fill="x", pady=(5, 10))
        self.keep_days_entry.insert(0, str(self.server_config.get('keep_backups_days', 30)))
        
        # Habilitado
        self.enabled_var = ctk.BooleanVar(value=self.server_config.get('enabled', True))
        ctk.CTkCheckBox(main_frame, text="Servidor habilitado", 
                       variable=self.enabled_var).pack(anchor="w", pady=(10, 5))
        
        # Botones
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.pack(fill="x", padx=20, pady=(10, 20))
        
        ctk.CTkButton(button_frame, text="Cancelar", command=self.cancel, 
                     fg_color="gray", hover_color="darkgray").pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="Guardar", command=self.save,
                     fg_color="green", hover_color="darkgreen").pack(side="right", padx=5)
    
    def browse_backup_dir(self):
        """Buscar directorio de respaldo"""
        dir_path = filedialog.askdirectory(title="Seleccionar directorio de respaldo")
        if dir_path:
            self.backup_dir_entry.delete(0, "end")
            self.backup_dir_entry.insert(0, dir_path)
    
    def browse_mysqldump(self):
        """Buscar mysqldump.exe"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar mysqldump.exe",
            filetypes=[("Ejecutables", "*.exe"), ("Todos", "*.*")]
        )
        if file_path:
            self.mysqldump_entry.delete(0, "end")
            self.mysqldump_entry.insert(0, file_path)
    
    def browse_7zip(self):
        """Buscar 7z.exe"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar 7z.exe",
            filetypes=[("Ejecutables", "*.exe"), ("Todos", "*.*")]
        )
        if file_path:
            self.sevenzip_entry.delete(0, "end")
            self.sevenzip_entry.insert(0, file_path)
    
    def validate_form(self):
        """Valida el formulario"""
        if not self.name_entry.get().strip():
            messagebox.showerror("Error", "El nombre del servidor es requerido", parent=self)
            return False
        
        if not self.host_entry.get().strip():
            messagebox.showerror("Error", "El host es requerido", parent=self)
            return False
        
        try:
            port = int(self.port_entry.get())
            if port < 1 or port > 65535:
                raise ValueError()
        except:
            messagebox.showerror("Error", "Puerto inválido (1-65535)", parent=self)
            return False
        
        if not self.user_entry.get().strip():
            messagebox.showerror("Error", "El usuario es requerido", parent=self)
            return False
        
        if not self.backup_dir_entry.get().strip():
            messagebox.showerror("Error", "El directorio de respaldo es requerido", parent=self)
            return False
        
        if not self.mysqldump_entry.get().strip():
            messagebox.showerror("Error", "La ruta de mysqldump es requerida", parent=self)
            return False
        
        if not self.sevenzip_entry.get().strip():
            messagebox.showerror("Error", "La ruta de 7-Zip es requerida", parent=self)
            return False
        
        try:
            days = int(self.keep_days_entry.get())
            if days < 0:
                raise ValueError()
        except:
            messagebox.showerror("Error", "Días de retención inválido (0 o mayor)", parent=self)
            return False
        
        return True
    
    def save(self):
        """Guarda el formulario"""
        if not self.validate_form():
            return
        
        self.result = {
            'name': self.name_entry.get().strip(),
            'host': self.host_entry.get().strip(),
            'port': int(self.port_entry.get()),
            'user': self.user_entry.get().strip(),
            'password': self.password_entry.get(),
            'databases': self.databases_entry.get().strip(),
            'backup_dir': self.backup_dir_entry.get().strip(),
            'mysqldump_path': self.mysqldump_entry.get().strip(),
            'seven_zip_path': self.sevenzip_entry.get().strip(),
            'delete_sql_after_compress': self.delete_sql_var.get(),
            'keep_backups_days': int(self.keep_days_entry.get()),
            'enabled': self.enabled_var.get()
        }
        
        self.destroy()
    
    def cancel(self):
        """Cancela el formulario"""
        self.result = None
        self.destroy()


class ServerBackupFrame(ctk.CTkFrame):
    """Frame individual para cada servidor con su progressbar"""
    
    def __init__(self, master, server_config, backup_callback, **kwargs):
        super().__init__(master, **kwargs)
        
        self.server_config = server_config
        self.backup_callback = backup_callback
        
        self.configure(fg_color=("gray85", "gray20"), corner_radius=10)
        
        # Grid configuration
        self.grid_columnconfigure(1, weight=1)
        
        # Checkbox para habilitar/deshabilitar
        self.enabled_var = ctk.BooleanVar(value=server_config.get('enabled', True))
        self.checkbox = ctk.CTkCheckBox(
            self,
            text="",
            variable=self.enabled_var,
            width=30
        )
        self.checkbox.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        # Nombre del servidor
        name_label = ctk.CTkLabel(
            self,
            text=server_config['name'],
            font=ctk.CTkFont(size=14, weight="bold")
        )
        name_label.grid(row=0, column=1, padx=10, pady=(10, 5), sticky="w")
        
        # Info del servidor
        info_text = f"{server_config['host']}:{server_config['port']}"
        info_label = ctk.CTkLabel(
            self,
            text=info_text,
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        info_label.grid(row=1, column=1, padx=10, pady=(0, 5), sticky="w")
        
        # Progress bar
        self.progress = ctk.CTkProgressBar(
            self,
            mode="determinate",
            height=15
        )
        self.progress.grid(row=2, column=1, columnspan=2, padx=10, pady=5, sticky="ew")
        self.progress.set(0)
        
        # Estado
        self.status_label = ctk.CTkLabel(
            self,
            text="Listo",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        self.status_label.grid(row=3, column=1, padx=10, pady=(0, 5), sticky="w")
        
        # Último respaldo
        last_backup = self.get_last_backup_info()
        self.last_backup_label = ctk.CTkLabel(
            self,
            text=last_backup,
            font=ctk.CTkFont(size=10),
            text_color="gray60"
        )
        self.last_backup_label.grid(row=4, column=1, padx=10, pady=(0, 10), sticky="w")
        
        # Botones de acción
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=0, column=2, rowspan=2, padx=10, pady=10, sticky="e")
        
        self.duplicate_btn = ctk.CTkButton(
            btn_frame,
            text="📋",
            width=40,
            command=self.duplicate_server,
            fg_color="blue",
            hover_color="darkblue"
        )
        self.duplicate_btn.pack(side="left", padx=2)
        
        self.edit_btn = ctk.CTkButton(
            btn_frame,
            text="✏️",
            width=40,
            command=self.edit_server,
            fg_color="gray40",
            hover_color="gray30"
        )
        self.edit_btn.pack(side="left", padx=2)
        
        self.delete_btn = ctk.CTkButton(
            btn_frame,
            text="🗑️",
            width=40,
            command=self.delete_server,
            fg_color="red",
            hover_color="darkred"
        )
        self.delete_btn.pack(side="left", padx=2)
        
        self.backup_btn = ctk.CTkButton(
            btn_frame,
            text="Respaldar",
            width=100,
            command=self.start_backup
        )
        self.backup_btn.pack(side="left", padx=2)
    
    def get_last_backup_info(self):
        """Obtiene información del último respaldo"""
        backup_dir = self.server_config.get('backup_dir', '')
        
        if not os.path.exists(backup_dir):
            return "Último respaldo: Nunca"
        
        # Buscar el archivo .7z más reciente
        archivos_7z = [f for f in os.listdir(backup_dir) if f.endswith('.7z')]
        
        if not archivos_7z:
            return "Último respaldo: Nunca"
        
        # Obtener el más reciente
        archivos_7z.sort(reverse=True)
        archivo_mas_reciente = archivos_7z[0]
        ruta_completa = os.path.join(backup_dir, archivo_mas_reciente)
        
        # Obtener fecha y tamaño
        fecha_modificacion = datetime.fromtimestamp(os.path.getmtime(ruta_completa))
        tamaño_mb = os.path.getsize(ruta_completa) / (1024 * 1024)
        
        fecha_str = fecha_modificacion.strftime("%d/%m/%Y %H:%M")
        return f"Último respaldo: {fecha_str} ({tamaño_mb:.1f} MB)"
    
    def start_backup(self):
        """Inicia el respaldo en un thread separado"""
        if not self.enabled_var.get():
            messagebox.showwarning(
                "Servidor deshabilitado",
                f"El servidor '{self.server_config['name']}' está deshabilitado"
            )
            return
        
        self.backup_callback(self)
    
    def edit_server(self):
        """Abre el diálogo para editar el servidor"""
        # Obtener la ventana principal
        parent = self.master
        while parent.master:
            parent = parent.master
        
        # Abrir diálogo de edición
        dialog = ServerFormDialog(parent, self.server_config, "Editar Servidor")
        parent.wait_window(dialog)
        
        if dialog.result:
            # Actualizar configuración
            self.server_config.update(dialog.result)
            
            # Actualizar la interfaz
            self.update_display()
            
            # Notificar a la ventana principal para que guarde
            if hasattr(parent, 'save_servers_config'):
                parent.save_servers_config()
    
    def duplicate_server(self):
        """Duplica el servidor con una copia de su configuración"""
        # Obtener la ventana principal
        parent = self.master
        while parent.master:
            parent = parent.master
        
        # Duplicar servidor
        if hasattr(parent, 'duplicate_server'):
            parent.duplicate_server(self.server_config)
    
    def delete_server(self):
        """Elimina el servidor de la configuración"""
        # Obtener la ventana principal
        parent = self.master
        while parent.master:
            parent = parent.master
        
        # Confirmar eliminación
        response = messagebox.askyesno(
            "Confirmar Eliminación",
            f"¿Estás seguro de eliminar el servidor '{self.server_config['name']}'?\n\n" +
            "Esta acción no se puede deshacer.",
            parent=parent
        )
        
        if response:
            # Eliminar servidor
            if hasattr(parent, 'delete_server'):
                parent.delete_server(self.server_config)
    
    def update_display(self):
        """Actualiza la visualización del servidor"""
        # Encontrar y actualizar el label del nombre
        for widget in self.winfo_children():
            if isinstance(widget, ctk.CTkLabel):
                widget_text = widget.cget("text")
                # Actualizar nombre del servidor
                if hasattr(widget, '_font_size'):
                    if widget.cget("font")[1] == 14:  # Es el label del nombre
                        widget.configure(text=self.server_config['name'])
                # Actualizar info del host
                if ":" in str(widget_text) and widget.cget("text_color") == "gray":
                    widget.configure(text=f"{self.server_config['host']}:{self.server_config['port']}")
                    break
    
    def update_progress(self, value, status=""):
        """Actualiza el progressbar y el estado"""
        self.progress.set(value)
        if status:
            self.status_label.configure(text=status)
    
    def reset_progress(self):
        """Reinicia el progressbar"""
        self.progress.set(0)
        self.status_label.configure(text="Listo")
    
    def set_backup_running(self, running):
        """Activa/desactiva controles durante el respaldo"""
        state = "disabled" if running else "normal"
        self.backup_btn.configure(state=state)
        self.edit_btn.configure(state=state)
        self.delete_btn.configure(state=state)
        self.duplicate_btn.configure(state=state)
        self.checkbox.configure(state=state)


class BackupManagerApp(ctk.CTk):
    """Aplicación principal de gestión de respaldos"""
    
    def __init__(self):
        super().__init__()
        
        # Configuración de la ventana
        self.title("Gestor de Respaldos MySQL")
        self.geometry("900x700")
        
        # Tema
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Variables
        self.servers = []
        self.server_frames = []
        self.encryption_manager = None
        self.config_file = "servidores.json"
        self.scheduled_tasks = []
        self.scheduler_running = False
        self.scheduled_tasks_file = "scheduled_tasks.json"
        
        # Configurar grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Crear interfaz
        self.create_header()
        self.create_server_list()
        self.create_footer()
        
        # Cargar configuración si existe
        if os.path.exists(self.config_file):
            self.prompt_password_and_load()
        
        # Cargar tareas programadas
        self.load_scheduled_tasks()
    
    def create_header(self):
        """Crea el encabezado de la aplicación"""
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        header_frame.grid_columnconfigure(1, weight=1)
        
        # Título y reloj en la misma fila
        title_clock_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        title_clock_frame.grid(row=0, column=0, columnspan=5, pady=(0, 10), sticky="ew")
        title_clock_frame.grid_columnconfigure(1, weight=1)
        
        # Título
        title = ctk.CTkLabel(
            title_clock_frame,
            text="🗄️ Gestor de Respaldos MySQL",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title.pack(side="left", padx=10)
        
        # Reloj digital
        self.clock_label = ctk.CTkLabel(
            title_clock_frame,
            text="",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=("#1f6aa5", "#4a9eff")
        )
        self.clock_label.pack(side="right", padx=10)
        
        # Iniciar actualización del reloj
        self.update_clock()
        
        # Botones superiores
        btn_load = ctk.CTkButton(
            header_frame,
            text="Cargar Config",
            command=self.load_config,
            width=120
        )
        btn_load.grid(row=1, column=0, padx=5)
        
        btn_create = ctk.CTkButton(
            header_frame,
            text="Nueva Config",
            command=self.create_new_config,
            width=120
        )
        btn_create.grid(row=1, column=1, padx=5)
        
        btn_add_server = ctk.CTkButton(
            header_frame,
            text="➕ Agregar Servidor",
            command=self.add_server,
            width=140,
            fg_color="green",
            hover_color="darkgreen"
        )
        btn_add_server.grid(row=1, column=2, padx=5)
        
        btn_refresh = ctk.CTkButton(
            header_frame,
            text="Actualizar",
            command=self.refresh_servers,
            width=120
        )
        btn_refresh.grid(row=1, column=3, padx=5)
        
        btn_view_logs = ctk.CTkButton(
            header_frame,
            text="📋 Ver Logs",
            command=self.view_logs,
            width=120,
            fg_color="orange",
            hover_color="darkorange"
        )
        btn_view_logs.grid(row=1, column=4, padx=5)
        
        btn_schedule = ctk.CTkButton(
            header_frame,
            text="⏰ Tareas Programadas",
            command=self.manage_scheduled_tasks,
            width=160,
            fg_color="purple",
            hover_color="darkviolet"
        )
        btn_schedule.grid(row=1, column=5, padx=5)
    
    def create_server_list(self):
        """Crea el área de lista de servidores con scroll"""
        # Frame contenedor con scrollbar
        self.scrollable_frame = ctk.CTkScrollableFrame(
            self,
            label_text="Servidores Configurados",
            label_font=ctk.CTkFont(size=16, weight="bold")
        )
        self.scrollable_frame.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.scrollable_frame.grid_columnconfigure(0, weight=1)
    
    def create_footer(self):
        """Crea el pie con botones de acción"""
        footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        footer_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
        footer_frame.grid_columnconfigure(0, weight=1)
        
        # Botón de respaldar todos
        btn_backup_all = ctk.CTkButton(
            footer_frame,
            text="🚀 Respaldar Todos los Servidores",
            command=self.backup_all_servers,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="green",
            hover_color="darkgreen"
        )
        btn_backup_all.grid(row=0, column=0, pady=10, sticky="ew")
    
    def prompt_password_and_load(self):
        """Solicita contraseña y carga la configuración"""
        dialog = ctk.CTkInputDialog(
            text="Ingresa la contraseña maestra:",
            title="Contraseña Requerida"
        )
        password = dialog.get_input()
        
        if password:
            try:
                self.encryption_manager = EncryptionManager(password)
                self.servers = self.encryption_manager.cargar_configuracion(self.config_file)
                self.load_server_frames()
                messagebox.showinfo("Éxito", f"Se cargaron {len(self.servers)} servidor(es)")
            except Exception as e:
                messagebox.showerror("Error", f"Error al cargar configuración:\n{e}")
    
    def load_config(self):
        """Carga un archivo de configuración"""
        file_path = filedialog.askopenfilename(
            title="Seleccionar archivo de configuración",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not file_path:
            return
        
        self.config_file = file_path
        self.prompt_password_and_load()
    
    def create_new_config(self):
        """Crea una nueva configuración"""
        # Abrir ventana de diálogo para crear configuración
        messagebox.showinfo(
            "Crear Configuración",
            "Para crear una configuración nueva, ejecuta:\n\npython encryption_manager.py"
        )
    
    def add_server(self):
        """Agrega un nuevo servidor"""
        if not self.encryption_manager:
            messagebox.showwarning(
                "Sin Configuración",
                "Primero debes cargar o crear una configuración con contraseña"
            )
            return
        
        # Abrir diálogo para nuevo servidor
        dialog = ServerFormDialog(self, None, "Agregar Nuevo Servidor")
        self.wait_window(dialog)
        
        if dialog.result:
            # Agregar a la lista
            self.servers.append(dialog.result)
            
            # Guardar en archivo
            self.save_servers_config()
            
            # Recargar la interfaz
            self.load_server_frames()
            
            messagebox.showinfo("Éxito", f"Servidor '{dialog.result['name']}' agregado correctamente")
    
    def save_servers_config(self):
        """Guarda la configuración de servidores en el archivo JSON"""
        try:
            self.encryption_manager.guardar_configuracion(self.config_file, self.servers)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar configuración:\n{e}")
    
    def duplicate_server(self, server_config):
        """Duplica un servidor existente"""
        # Crear copia del servidor
        new_server = server_config.copy()
        new_server['name'] = f"{server_config['name']} (Copia)"
        
        # Abrir diálogo para editar la copia
        dialog = ServerFormDialog(self, new_server, "Duplicar Servidor")
        self.wait_window(dialog)
        
        if dialog.result:
            # Agregar a la lista
            self.servers.append(dialog.result)
            
            # Guardar en archivo
            self.save_servers_config()
            
            # Recargar la interfaz
            self.load_server_frames()
            
            messagebox.showinfo("Éxito", f"Servidor '{dialog.result['name']}' duplicado correctamente")
    
    def delete_server(self, server_config):
        """Elimina un servidor de la configuración"""
        try:
            # Buscar y eliminar el servidor
            for i, server in enumerate(self.servers):
                if (server['name'] == server_config['name'] and 
                    server['host'] == server_config['host'] and
                    server['port'] == server_config['port']):
                    self.servers.pop(i)
                    break
            
            # Guardar en archivo
            self.save_servers_config()
            
            # Recargar la interfaz
            self.load_server_frames()
            
            messagebox.showinfo("Éxito", f"Servidor '{server_config['name']}' eliminado correctamente")
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar servidor:\n{e}")
    
    def view_logs(self):
        """Abre una ventana para ver los logs de errores"""
        # Crear ventana de logs
        log_window = ctk.CTkToplevel(self)
        log_window.title("Logs de Respaldos")
        log_window.geometry("900x600")
        
        # Centrar ventana
        log_window.update_idletasks()
        x = (log_window.winfo_screenwidth() // 2) - (900 // 2)
        y = (log_window.winfo_screenheight() // 2) - (600 // 2)
        log_window.geometry(f"+{x}+{y}")
        
        # Hacer modal
        log_window.transient(self)
        log_window.grab_set()
        
        # Frame superior con botones
        top_frame = ctk.CTkFrame(log_window)
        top_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(top_frame, text="📋 Logs del Sistema", 
                    font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=10)
        
        ctk.CTkButton(top_frame, text="🔄 Actualizar", 
                     command=lambda: self.refresh_log_view(text_widget)).pack(side="right", padx=5)
        
        ctk.CTkButton(top_frame, text="📁 Abrir Carpeta Logs", 
                     command=lambda: os.startfile("logs")).pack(side="right", padx=5)
        
        # Tabs para diferentes vistas
        tabview = ctk.CTkTabview(log_window)
        tabview.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Tab de errores
        tabview.add("Errores Recientes")
        
        # Text widget para errores
        error_frame = ctk.CTkFrame(tabview.tab("Errores Recientes"))
        error_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        text_widget = ctk.CTkTextbox(error_frame, font=ctk.CTkFont(family="Consolas", size=11))
        text_widget.pack(fill="both", expand=True)
        
        # Cargar errores
        self.refresh_log_view(text_widget)
        
        # Tab de información general
        tabview.add("Información General")
        
        info_frame = ctk.CTkFrame(tabview.tab("Información General"))
        info_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        info_text = ctk.CTkTextbox(info_frame, font=ctk.CTkFont(family="Consolas", size=11))
        info_text.pack(fill="both", expand=True)
        
        # Cargar información
        self.load_info_log(info_text)
    
    def refresh_log_view(self, text_widget):
        """Refresca la vista de logs de errores"""
        text_widget.delete("1.0", "end")
        
        errors = backup_logger.get_recent_errors(limit=50)
        
        if not errors:
            text_widget.insert("1.0", "No hay errores registrados.\n\n✅ Todo funciona correctamente!")
        else:
            text_widget.insert("1.0", f"Últimos {len(errors)} errores:\n\n")
            text_widget.insert("end", "".join(errors))
    
    def load_info_log(self, text_widget):
        """Carga el log de información general"""
        text_widget.delete("1.0", "end")
        
        log_path = os.path.join("logs", "backup_info.log")
        
        if not os.path.exists(log_path):
            text_widget.insert("1.0", "No hay información registrada aún.")
            return
        
        try:
            with open(log_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                recent_lines = lines[-100:] if len(lines) > 100 else lines
                text_widget.insert("1.0", "Últimas 100 entradas:\n\n")
                text_widget.insert("end", "".join(recent_lines))
        except Exception as e:
            text_widget.insert("1.0", f"Error al cargar logs: {e}")
    
    def update_clock(self):
        """Actualiza el reloj digital cada segundo"""
        now = datetime.now()
        time_string = now.strftime("%H:%M:%S")
        date_string = now.strftime("%d/%m/%Y")
        self.clock_label.configure(text=f"🕒 {time_string} | {date_string}")
        
        # Actualizar cada segundo
        self.after(1000, self.update_clock)
    
    def manage_scheduled_tasks(self):
        """Abre la ventana de gestión de tareas programadas"""
        ScheduledTasksWindow(self)
    
    def load_scheduled_tasks(self):
        """Carga las tareas programadas desde el archivo"""
        if os.path.exists(self.scheduled_tasks_file):
            try:
                with open(self.scheduled_tasks_file, 'r', encoding='utf-8') as f:
                    self.scheduled_tasks = json.load(f)
                self.setup_scheduler()
            except Exception as e:
                print(f"Error al cargar tareas programadas: {e}")
    
    def save_scheduled_tasks(self):
        """Guarda las tareas programadas en el archivo"""
        try:
            with open(self.scheduled_tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self.scheduled_tasks, f, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar tareas programadas:\n{e}")
    
    def setup_scheduler(self):
        """Configura el scheduler con las tareas programadas"""
        # Limpiar tareas anteriores
        schedule.clear()
        
        # Configurar cada tarea
        for task in self.scheduled_tasks:
            if task.get('enabled', True):
                time_str = task['time']
                server_names = task['servers']
                
                # Programar tarea
                schedule.every().day.at(time_str).do(
                    self.run_scheduled_backup, server_names
                )
        
        # Iniciar scheduler si no está corriendo
        if not self.scheduler_running:
            self.scheduler_running = True
            self.run_scheduler()
    
    def run_scheduler(self):
        """Ejecuta el scheduler en un thread separado"""
        def scheduler_loop():
            while self.scheduler_running:
                schedule.run_pending()
                time_module.sleep(1)
        
        thread = threading.Thread(target=scheduler_loop, daemon=True)
        thread.start()
    
    def run_scheduled_backup(self, server_names):
        """Ejecuta respaldo programado para los servidores especificados"""
        backup_logger.log_info("SCHEDULER", f"Ejecutando respaldo programado para: {', '.join(server_names)}")
        
        for frame in self.server_frames:
            if frame.server_config['name'] in server_names and frame.enabled_var.get():
                self.after(0, lambda f=frame: self.backup_server(f))
    
    def load_server_frames(self):
        """Carga los frames de servidores"""
        # Limpiar frames existentes
        for frame in self.server_frames:
            frame.destroy()
        self.server_frames.clear()
        
        # Crear un frame para cada servidor
        for i, server in enumerate(self.servers):
            frame = ServerBackupFrame(
                self.scrollable_frame,
                server,
                self.backup_server
            )
            frame.grid(row=i, column=0, padx=10, pady=10, sticky="ew")
            self.server_frames.append(frame)
    
    def refresh_servers(self):
        """Actualiza la información de los servidores"""
        for frame in self.server_frames:
            last_backup = frame.get_last_backup_info()
            frame.last_backup_label.configure(text=last_backup)
    
    def backup_server(self, server_frame):
        """Realiza el respaldo de un servidor específico"""
        def run_backup():
            server_frame.set_backup_running(True)
            server_frame.update_progress(0, "Iniciando...")
            
            try:
                config = server_frame.server_config
                server_name = config['name']
                
                # Log inicio de respaldo
                backup_logger.log_info(server_name, "Iniciando proceso de respaldo")
                
                # Verificar requisitos
                server_frame.update_progress(0.1, "Verificando requisitos...")
                if not self.verificar_requisitos(config):
                    backup_logger.log_error(server_name, "REQUISITOS", "Faltan herramientas necesarias",
                                          f"mysqldump: {config.get('mysqldump_path')}, 7-Zip: {config.get('seven_zip_path')}")
                    raise Exception("Faltan herramientas necesarias")
                
                # Crear directorio
                server_frame.update_progress(0.2, "Creando directorios...")
                if not self.crear_directorio_backup(config):
                    backup_logger.log_error(server_name, "DIRECTORIO", "No se pudo crear el directorio",
                                          config.get('backup_dir'))
                    raise Exception("No se pudo crear el directorio")
                
                # Generar nombre de archivo
                nombre_base = self.generar_nombre_archivo(config['name'])
                
                # Ejecutar mysqldump
                server_frame.update_progress(0.3, "Ejecutando mysqldump...")
                archivo_sql = self.ejecutar_mysqldump(config, nombre_base, server_frame)
                if not archivo_sql:
                    backup_logger.log_error(server_name, "MYSQLDUMP", "Error al crear respaldo SQL",
                                          f"Host: {config['host']}:{config['port']}, DB: {config['databases']}")
                    raise Exception("Error al crear respaldo SQL")
                
                # Comprimir
                server_frame.update_progress(0.7, "Comprimiendo con 7-Zip...")
                archivo_7z = self.comprimir_7z(config, archivo_sql, server_frame)
                if not archivo_7z:
                    backup_logger.log_error(server_name, "COMPRESIÓN", "Error al comprimir",
                                          f"Archivo: {archivo_sql}")
                    raise Exception("Error al comprimir")
                
                # Eliminar SQL si está configurado
                if config.get('delete_sql_after_compress', True) and os.path.exists(archivo_sql):
                    os.remove(archivo_sql)
                
                # Limpiar respaldos antiguos
                server_frame.update_progress(0.95, "Limpiando respaldos antiguos...")
                self.limpiar_respaldos_antiguos(config)
                
                # Obtener tamaño del archivo
                file_size_mb = os.path.getsize(archivo_7z) / (1024 * 1024)
                file_size_str = f"{file_size_mb:.2f} MB"
                
                # Log de éxito
                backup_logger.log_success(server_name, f"Respaldo completado: {os.path.basename(archivo_7z)}", file_size_str)
                
                # Completado
                server_frame.update_progress(1.0, "✅ Completado")
                
                # Actualizar info del último respaldo
                self.after(500, lambda: server_frame.last_backup_label.configure(
                    text=server_frame.get_last_backup_info()
                ))
                
            except Exception as e:
                # Log del error general
                backup_logger.log_error(config['name'], "GENERAL", str(e), 
                                      f"Fase: {server_frame.status_label.cget('text')}")
                server_frame.update_progress(0, f"❌ Error: {str(e)}")
                messagebox.showerror("Error de Respaldo", f"Error al respaldar {config['name']}:\n{e}")
            
            finally:
                server_frame.set_backup_running(False)
        
        # Ejecutar en thread separado
        thread = threading.Thread(target=run_backup, daemon=True)
        thread.start()
    
    def backup_all_servers(self):
        """Respalda todos los servidores habilitados"""
        enabled_servers = [frame for frame in self.server_frames if frame.enabled_var.get()]
        
        if not enabled_servers:
            messagebox.showwarning("Sin servidores", "No hay servidores habilitados para respaldar")
            return
        
        response = messagebox.askyesno(
            "Confirmar",
            f"¿Respaldar {len(enabled_servers)} servidor(es)?\n\nEsto puede tomar varios minutos."
        )
        
        if not response:
            return
        
        # Respaldar cada servidor en secuencia
        def backup_sequence():
            for frame in enabled_servers:
                self.backup_server(frame)
                # Esperar a que termine (simplificado)
                import time
                time.sleep(1)
        
        thread = threading.Thread(target=backup_sequence, daemon=True)
        thread.start()
    
    # ==================== Métodos de respaldo ====================
    
    def verificar_requisitos(self, config):
        """Verifica que existan las herramientas necesarias"""
        mysqldump_path = config.get('mysqldump_path', '')
        seven_zip_path = config.get('seven_zip_path', '')
        
        if not os.path.exists(mysqldump_path):
            messagebox.showerror("Error", f"No se encuentra mysqldump en:\n{mysqldump_path}")
            return False
        
        if not os.path.exists(seven_zip_path):
            messagebox.showerror("Error", f"No se encuentra 7-Zip en:\n{seven_zip_path}")
            return False
        
        return True
    
    def crear_directorio_backup(self, config):
        """Crea el directorio de respaldos si no existe"""
        backup_dir = config.get('backup_dir', '')
        
        if not os.path.exists(backup_dir):
            try:
                os.makedirs(backup_dir)
            except Exception as e:
                messagebox.showerror("Error", f"Error al crear directorio:\n{e}")
                return False
        return True
    
    def generar_nombre_archivo(self, server_name):
        """Genera nombre de archivo con fecha y hora"""
        ahora = datetime.now()
        fecha_hora = ahora.strftime("%Y%m%d_%H%M")
        # Limpiar nombre del servidor
        server_clean = server_name.replace(' ', '_').replace(':', '')
        return f"{server_clean}_{fecha_hora}"
    
    def ejecutar_mysqldump(self, config, nombre_base, server_frame):
        """Ejecuta mysqldump para crear el respaldo"""
        archivo_sql = os.path.join(config['backup_dir'], f"{nombre_base}.sql")
        
        # Construir comando mysqldump
        cmd = [
            config['mysqldump_path'],
            f"--host={config['host']}",
            f"--port={config['port']}",
            f"--user={config['user']}",
            f"--password={config['password']}",
        ]
        
        # Agregar bases de datos
        if config['databases'] == '--all-databases':
            cmd.append('--all-databases')
        else:
            cmd.append('--databases')
            cmd.extend(config['databases'].split())
        
        # Opciones adicionales
        cmd.extend([
            '--single-transaction',
            '--quick',
            '--lock-tables=false',
            '--column-statistics=0',  # Compatibilidad con MySQL 5.7 y anteriores
        ])
        
        try:
            with open(archivo_sql, 'w', encoding='utf-8') as f:
                resultado = subprocess.run(
                    cmd,
                    stdout=f,
                    stderr=subprocess.PIPE,
                    text=True
                )
            
            if resultado.returncode != 0:
                if os.path.exists(archivo_sql):
                    os.remove(archivo_sql)
                error_msg = resultado.stderr[:500]  # Limitar tamaño del error
                backup_logger.log_error(config['name'], "MYSQLDUMP_EXEC", error_msg,
                                      f"ReturnCode: {resultado.returncode}")
                raise Exception(f"mysqldump error: {resultado.stderr}")
            
            return archivo_sql
            
        except subprocess.SubprocessError as e:
            if os.path.exists(archivo_sql):
                os.remove(archivo_sql)
            backup_logger.log_error(config['name'], "MYSQLDUMP_PROCESS", str(e),
                                  f"Comando: {' '.join(cmd[:5])}...")
            raise
        except Exception as e:
            if os.path.exists(archivo_sql):
                os.remove(archivo_sql)
            backup_logger.log_error(config['name'], "MYSQLDUMP_UNKNOWN", str(e))
            raise
    
    def comprimir_7z(self, config, archivo_sql, server_frame):
        """Comprime el archivo SQL con 7-Zip"""
        archivo_7z = archivo_sql.replace('.sql', '.7z')
        
        cmd = [
            config['seven_zip_path'],
            'a',
            '-mx9',
            '-t7z',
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
                error_msg = resultado.stderr[:500]
                backup_logger.log_error(config['name'], "7ZIP_EXEC", error_msg,
                                      f"ReturnCode: {resultado.returncode}")
                raise Exception(f"7z error: {resultado.stderr}")
            
            if os.path.exists(archivo_7z):
                return archivo_7z
            else:
                backup_logger.log_error(config['name'], "7ZIP_OUTPUT", "No se generó el archivo comprimido",
                                      f"Esperado: {archivo_7z}")
                raise Exception("No se generó el archivo comprimido")
                
        except subprocess.SubprocessError as e:
            backup_logger.log_error(config['name'], "7ZIP_PROCESS", str(e))
            raise
        except Exception as e:
            backup_logger.log_error(config['name'], "7ZIP_UNKNOWN", str(e))
            raise
    
    def limpiar_respaldos_antiguos(self, config):
        """Elimina respaldos antiguos según configuración"""
        keep_days = config.get('keep_backups_days', 0)
        
        if keep_days <= 0:
            return
        
        try:
            ahora = datetime.now()
            backup_dir = config['backup_dir']
            
            for archivo in os.listdir(backup_dir):
                if archivo.endswith('.7z') or archivo.endswith('.sql'):
                    ruta_completa = os.path.join(backup_dir, archivo)
                    fecha_archivo = datetime.fromtimestamp(os.path.getmtime(ruta_completa))
                    dias_antiguedad = (ahora - fecha_archivo).days
                    
                    if dias_antiguedad > keep_days:
                        os.remove(ruta_completa)
                        
        except Exception as e:
            print(f"Error al limpiar archivos antiguos: {e}")


def main():
    """Función principal"""
    app = BackupManagerApp()
    app.mainloop()


if __name__ == "__main__":
    main()
