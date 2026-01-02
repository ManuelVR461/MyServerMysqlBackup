#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ventana de gestión de tareas programadas
"""

import customtkinter as ctk
from tkinter import messagebox
import json


class ScheduledTasksWindow(ctk.CTkToplevel):
    """Ventana para gestionar tareas programadas de respaldos"""
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.parent = parent
        self.title("⏰ Tareas Programadas")
        self.geometry("800x600")
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"+{x}+{y}")
        
        # Hacer modal
        self.transient(parent)
        self.grab_set()
        
        self.create_ui()
        self.load_tasks()
    
    def create_ui(self):
        """Crea la interfaz de usuario"""
        # Header
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            header_frame,
            text="⏰ Tareas Programadas de Respaldo",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(side="left")
        
        ctk.CTkButton(
            header_frame,
            text="➕ Nueva Tarea",
            command=self.add_task,
            fg_color="green",
            hover_color="darkgreen",
            width=120
        ).pack(side="right", padx=5)
        
        # Lista de tareas
        self.tasks_frame = ctk.CTkScrollableFrame(
            self,
            label_text="Tareas Configuradas"
        )
        self.tasks_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Footer
        footer_frame = ctk.CTkFrame(self, fg_color="transparent")
        footer_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        ctk.CTkLabel(
            footer_frame,
            text="💡 Las tareas se ejecutarán automáticamente a la hora configurada",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        ).pack()
    
    def load_tasks(self):
        """Carga las tareas existentes"""
        # Limpiar frame
        for widget in self.tasks_frame.winfo_children():
            widget.destroy()
        
        if not self.parent.scheduled_tasks:
            ctk.CTkLabel(
                self.tasks_frame,
                text="No hay tareas programadas.\n\nHaz clic en 'Nueva Tarea' para crear una.",
                font=ctk.CTkFont(size=12),
                text_color="gray"
            ).pack(pady=50)
            return
        
        # Crear frame para cada tarea
        for i, task in enumerate(self.parent.scheduled_tasks):
            task_frame = TaskFrame(self.tasks_frame, task, i, self)
            task_frame.pack(fill="x", padx=10, pady=5)
    
    def add_task(self):
        """Agrega una nueva tarea"""
        if not self.parent.servers:
            messagebox.showwarning(
                "Sin Servidores",
                "Primero debes configurar al menos un servidor"
            )
            return
        
        # Abrir diálogo para nueva tarea
        dialog = TaskDialog(self, None, self.parent.servers)
        self.wait_window(dialog)
        
        if dialog.result:
            self.parent.scheduled_tasks.append(dialog.result)
            self.parent.save_scheduled_tasks()
            self.parent.setup_scheduler()
            self.load_tasks()
    
    def edit_task(self, task_index):
        """Edita una tarea existente"""
        task = self.parent.scheduled_tasks[task_index]
        
        dialog = TaskDialog(self, task, self.parent.servers)
        self.wait_window(dialog)
        
        if dialog.result:
            self.parent.scheduled_tasks[task_index] = dialog.result
            self.parent.save_scheduled_tasks()
            self.parent.setup_scheduler()
            self.load_tasks()
    
    def delete_task(self, task_index):
        """Elimina una tarea"""
        response = messagebox.askyesno(
            "Confirmar Eliminación",
            "¿Estás seguro de eliminar esta tarea programada?",
            parent=self
        )
        
        if response:
            self.parent.scheduled_tasks.pop(task_index)
            self.parent.save_scheduled_tasks()
            self.parent.setup_scheduler()
            self.load_tasks()
    
    def toggle_task(self, task_index):
        """Activa/desactiva una tarea"""
        task = self.parent.scheduled_tasks[task_index]
        task['enabled'] = not task.get('enabled', True)
        self.parent.save_scheduled_tasks()
        self.parent.setup_scheduler()
        self.load_tasks()


class TaskFrame(ctk.CTkFrame):
    """Frame para mostrar una tarea programada"""
    
    def __init__(self, master, task, index, parent_window):
        super().__init__(master, fg_color=("gray85", "gray20"), corner_radius=10)
        
        self.task = task
        self.index = index
        self.parent_window = parent_window
        
        # Grid config
        self.grid_columnconfigure(1, weight=1)
        
        # Checkbox habilitado
        enabled = task.get('enabled', True)
        self.enabled_var = ctk.BooleanVar(value=enabled)
        checkbox = ctk.CTkCheckBox(
            self,
            text="",
            variable=self.enabled_var,
            command=lambda: parent_window.toggle_task(index),
            width=30
        )
        checkbox.grid(row=0, column=0, padx=10, pady=10, sticky="w")
        
        # Info de la tarea
        info_frame = ctk.CTkFrame(self, fg_color="transparent")
        info_frame.grid(row=0, column=1, padx=10, pady=10, sticky="ew")
        
        # Hora
        time_label = ctk.CTkLabel(
            info_frame,
            text=f"⏰ {task['time']}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        time_label.pack(anchor="w")
        
        # Servidores
        servers_text = ", ".join(task['servers'])
        if len(servers_text) > 60:
            servers_text = servers_text[:60] + "..."
        
        servers_label = ctk.CTkLabel(
            info_frame,
            text=f"Servidores: {servers_text}",
            font=ctk.CTkFont(size=11),
            text_color="gray"
        )
        servers_label.pack(anchor="w")
        
        # Botones
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=0, column=2, padx=10, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="✏️",
            width=40,
            command=lambda: parent_window.edit_task(index),
            fg_color="gray40",
            hover_color="gray30"
        ).pack(side="left", padx=2)
        
        ctk.CTkButton(
            btn_frame,
            text="🗑️",
            width=40,
            command=lambda: parent_window.delete_task(index),
            fg_color="red",
            hover_color="darkred"
        ).pack(side="left", padx=2)


class TaskDialog(ctk.CTkToplevel):
    """Diálogo para crear/editar una tarea programada"""
    
    def __init__(self, parent, task=None, servers=None):
        super().__init__(parent)
        
        self.title("Configurar Tarea Programada")
        self.geometry("500x500")
        
        # Centrar
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.winfo_screenheight() // 2) - (500 // 2)
        self.geometry(f"+{x}+{y}")
        
        # Modal
        self.transient(parent)
        self.grab_set()
        
        self.result = None
        self.task = task or {}
        self.servers = servers
        
        self.create_form()
    
    def create_form(self):
        """Crea el formulario"""
        main_frame = ctk.CTkScrollableFrame(self)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Hora
        ctk.CTkLabel(
            main_frame,
            text="⏰ Hora de Ejecución:",
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", pady=(10, 0))
        
        time_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        time_frame.pack(fill="x", pady=5)
        
        # Hora
        ctk.CTkLabel(time_frame, text="Hora:").pack(side="left", padx=(0, 5))
        self.hour_entry = ctk.CTkEntry(time_frame, width=60, placeholder_text="00")
        self.hour_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(time_frame, text=":").pack(side="left")
        
        # Minutos
        ctk.CTkLabel(time_frame, text="Min:").pack(side="left", padx=(10, 5))
        self.minute_entry = ctk.CTkEntry(time_frame, width=60, placeholder_text="00")
        self.minute_entry.pack(side="left", padx=5)
        
        # Cargar tiempo si existe
        if 'time' in self.task:
            time_parts = self.task['time'].split(':')
            self.hour_entry.insert(0, time_parts[0])
            self.minute_entry.insert(0, time_parts[1])
        
        # Ejemplo
        ctk.CTkLabel(
            main_frame,
            text="Ejemplo: 02:30 = 2:30 AM, 14:30 = 2:30 PM",
            font=ctk.CTkFont(size=10),
            text_color="gray"
        ).pack(anchor="w", pady=(0, 10))
        
        # Servidores
        ctk.CTkLabel(
            main_frame,
            text="🖥️ Servidores a Respaldar:",
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", pady=(10, 5))
        
        # Frame de checkboxes
        self.server_vars = {}
        selected_servers = self.task.get('servers', [])
        
        for server in self.servers:
            var = ctk.BooleanVar(value=server['name'] in selected_servers)
            self.server_vars[server['name']] = var
            
            ctk.CTkCheckBox(
                main_frame,
                text=f"{server['name']} ({server['host']})",
                variable=var
            ).pack(anchor="w", pady=2, padx=10)
        
        # Habilitado
        self.enabled_var = ctk.BooleanVar(value=self.task.get('enabled', True))
        ctk.CTkCheckBox(
            main_frame,
            text="Tarea habilitada",
            variable=self.enabled_var
        ).pack(anchor="w", pady=(15, 5))
        
        # Botones
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(10, 20))
        
        ctk.CTkButton(
            btn_frame,
            text="Cancelar",
            command=self.cancel,
            fg_color="gray",
            hover_color="darkgray"
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Guardar",
            command=self.save,
            fg_color="green",
            hover_color="darkgreen"
        ).pack(side="right", padx=5)
    
    def validate(self):
        """Valida el formulario"""
        # Validar hora
        try:
            hour = int(self.hour_entry.get())
            minute = int(self.minute_entry.get())
            
            if hour < 0 or hour > 23:
                raise ValueError("Hora debe estar entre 0 y 23")
            if minute < 0 or minute > 59:
                raise ValueError("Minutos deben estar entre 0 y 59")
        except ValueError as e:
            messagebox.showerror("Error", f"Hora inválida: {e}", parent=self)
            return False
        
        # Validar que al menos un servidor esté seleccionado
        selected = [name for name, var in self.server_vars.items() if var.get()]
        if not selected:
            messagebox.showerror("Error", "Debes seleccionar al menos un servidor", parent=self)
            return False
        
        return True
    
    def save(self):
        """Guarda la tarea"""
        if not self.validate():
            return
        
        hour = int(self.hour_entry.get())
        minute = int(self.minute_entry.get())
        time_str = f"{hour:02d}:{minute:02d}"
        
        selected_servers = [name for name, var in self.server_vars.items() if var.get()]
        
        self.result = {
            'time': time_str,
            'servers': selected_servers,
            'enabled': self.enabled_var.get()
        }
        
        self.destroy()
    
    def cancel(self):
        """Cancela el diálogo"""
        self.result = None
        self.destroy()
