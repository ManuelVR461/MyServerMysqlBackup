# 🗄️ Gestor de Respaldos MySQL - Interfaz Gráfica

Sistema moderno de respaldos MySQL con interfaz gráfica, múltiples servidores, encriptación de credenciales y seguimiento en tiempo real.

## 📋 Características

✨ **Interfaz Moderna**: Diseñada con CustomTkinter (modo oscuro/claro)  
🔐 **Seguridad**: Credenciales encriptadas con Fernet (AES)  
📊 **Progreso en Tiempo Real**: Barra de progreso individual por servidor  
🎯 **Multi-Servidor**: Gestiona múltiples servidores desde una sola interfaz  
💾 **Compresión 7z**: Máxima compresión de respaldos  
🕒 **Historial**: Muestra fecha y tamaño del último respaldo  
⚙️ **Configurable**: Cada servidor con su propia configuración  
🧹 **Auto-limpieza**: Elimina respaldos antiguos automáticamente

## 🚀 Instalación

### 1. Activar entorno virtual
```bash
# Ya está activado en este proyecto (.venv)
```

### 2. Las dependencias ya están instaladas:
- ✅ customtkinter
- ✅ cryptography
- ✅ pillow

## 📁 Estructura del Proyecto

```
myserversbackup/
├── backup_manager.py          # Aplicación principal con GUI
├── encryption_manager.py      # Módulo de encriptación
├── crear_config.py           # Script para crear configuración inicial
├── backup_mysql_remoto.py    # Script original de respaldo (referencia)
└── servidores.json           # Configuración encriptada (se crea)
```

## 🎯 Uso Rápido

### Paso 1: Crear Configuración Inicial

```bash
python crear_config.py
```

Este script te pedirá:
- Una **contraseña maestra** (¡guárdala bien!)
- Creará `servidores.json` con 3 servidores de ejemplo

### Paso 2: Personalizar Configuración

Edita los servidores de ejemplo en `crear_config.py` antes de ejecutarlo, o edita el JSON después (necesitarás desencriptar).

Estructura de cada servidor:
```python
{
    "name": "Nombre del Servidor",           # Nombre descriptivo
    "host": "192.168.1.100",                # IP o dominio
    "port": 3306,                            # Puerto MySQL
    "user": "root",                          # Usuario MySQL
    "password": "contraseña",                # Contraseña (se encripta)
    "databases": "--all-databases",          # O "db1 db2 db3"
    "backup_dir": "C:\\scvresp\\servidor",  # Directorio destino
    "mysqldump_path": "C:\\ruta\\mysqldump.exe",
    "seven_zip_path": "C:\\Program Files\\7-Zip\\7z.exe",
    "delete_sql_after_compress": true,       # Eliminar .sql tras comprimir
    "keep_backups_days": 30,                 # Días a conservar (0=todos)
    "enabled": true                          # Habilitado/Deshabilitado
}
```

### Paso 3: Ejecutar la Aplicación

```bash
python backup_manager.py
```

## 🎨 Interfaz Gráfica

### Ventana Principal

```
┌─────────────────────────────────────────────────────┐
│        🗄️ Gestor de Respaldos MySQL                │
├─────────────────────────────────────────────────────┤
│  [Cargar Config] [Nueva Config] [Actualizar]       │
├─────────────────────────────────────────────────────┤
│  Servidores Configurados                            │
│  ┌───────────────────────────────────────────────┐ │
│  │ ☑ Servidor Producción         [Respaldar]    │ │
│  │   192.168.1.100:3306                          │ │
│  │   ████████████░░░░░░░░ 65%                    │ │
│  │   Estado: Comprimiendo...                     │ │
│  │   Último: 01/01/2026 14:30 (523.4 MB)        │ │
│  ├───────────────────────────────────────────────┤ │
│  │ ☑ Servidor Desarrollo         [Respaldar]    │ │
│  │   localhost:3306                              │ │
│  │   ████████████████████ 100%                   │ │
│  │   Estado: ✅ Completado                       │ │
│  │   Último: 01/01/2026 12:15 (145.2 MB)        │ │
│  └───────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────┤
│  [🚀 Respaldar Todos los Servidores]               │
└─────────────────────────────────────────────────────┘
```

### Funciones

#### Botones Superiores
- **Cargar Config**: Cargar archivo JSON diferente
- **Nueva Config**: Instrucciones para crear nueva configuración
- **Actualizar**: Refrescar información de últimos respaldos

#### Por Cada Servidor
- **Checkbox**: Habilitar/deshabilitar servidor
- **Nombre y Host**: Información del servidor
- **Barra de Progreso**: Progreso del respaldo en tiempo real
- **Estado**: Mensaje de estado actual
- **Último Respaldo**: Fecha y tamaño del último respaldo
- **Botón Respaldar**: Iniciar respaldo individual

#### Botón Inferior
- **Respaldar Todos**: Respalda todos los servidores habilitados en secuencia

## 🔐 Seguridad

### Encriptación de Credenciales

Las contraseñas se encriptan usando:
- **Algoritmo**: Fernet (AES de 128 bits)
- **Derivación de Clave**: PBKDF2-SHA256 (100,000 iteraciones)
- **Salt**: Fijo (para simplificar, en producción usar salt único)

### Contraseña Maestra

La contraseña maestra se usa para:
- Encriptar credenciales al guardar
- Desencriptar credenciales al cargar
- **¡IMPORTANTE!**: Si la pierdes, no podrás acceder a las credenciales

## 📊 Proceso de Respaldo

Cada respaldo sigue estos pasos:

1. **Verificar Requisitos** (10%)
   - Comprobar que exista mysqldump
   - Comprobar que exista 7-Zip

2. **Crear Directorios** (20%)
   - Crear directorio de respaldo si no existe

3. **Ejecutar mysqldump** (30-70%)
   - Conectar al servidor MySQL
   - Extraer base(s) de datos
   - Guardar en archivo .sql

4. **Comprimir con 7-Zip** (70-95%)
   - Comprimir .sql a .7z
   - Máxima compresión (nivel 9)

5. **Limpieza** (95-100%)
   - Eliminar .sql (opcional)
   - Eliminar respaldos antiguos

## 📝 Ejemplos de Uso

### Crear Configuración Personalizada

```python
# Editar crear_config.py y agregar tus servidores:

servidores = [
    {
        "name": "Mi Servidor Web",
        "host": "miservidor.com",
        "port": 3306,
        "user": "admin",
        "password": "mi_password_segura",
        "databases": "wordpress ecommerce",  # Solo estas DBs
        "backup_dir": "D:\\Backups\\Web",
        "mysqldump_path": "C:\\MySQL\\bin\\mysqldump.exe",
        "seven_zip_path": "C:\\Program Files\\7-Zip\\7z.exe",
        "delete_sql_after_compress": True,
        "keep_backups_days": 15,
        "enabled": True
    }
]
```

### Respaldar Solo Bases Específicas

```json
"databases": "wordpress ecommerce blog"
```

### Respaldar Todas las Bases

```json
"databases": "--all-databases"
```

### Conservar Respaldos por Más Tiempo

```json
"keep_backups_days": 90  // 3 meses
```

### Mantener Archivo SQL

```json
"delete_sql_after_compress": false
```

## ⚙️ Configuración Avanzada

### Cambiar Rutas de Herramientas

Si tienes MySQL o 7-Zip en otra ubicación:

```json
"mysqldump_path": "D:\\Herramientas\\MySQL\\bin\\mysqldump.exe",
"seven_zip_path": "D:\\Tools\\7-Zip\\7z.exe"
```

### Múltiples Directorios de Respaldo

Cada servidor puede tener su propio directorio:

```json
"backup_dir": "E:\\Respaldos\\Produccion"
"backup_dir": "E:\\Respaldos\\Desarrollo"
"backup_dir": "F:\\NAS\\Backups\\MySQL"
```

### Desactivar Limpieza Automática

Para conservar todos los respaldos:

```json
"keep_backups_days": 0
```

## 🛠️ Requisitos del Sistema

### Software Necesario

1. **Python 3.8+** ✅ (ya instalado)
2. **MySQL Client** (mysqldump)
   - Incluido en instalaciones de MySQL/MariaDB
   - Ruta típica: `C:\laragon\bin\mysql\mysql-X.X.X-winx64\bin\mysqldump.exe`
3. **7-Zip**
   - Descargar: https://www.7-zip.org/
   - Ruta típica: `C:\Program Files\7-Zip\7z.exe`

### Paquetes Python (ya instalados)

```
customtkinter>=5.0.0
cryptography>=41.0.0
pillow>=10.0.0
```

## 🐛 Solución de Problemas

### "No se encuentra mysqldump"

Verifica la ruta en tu configuración:
```bash
# Buscar mysqldump
dir "C:\laragon\bin\mysql\" /s /b | findstr mysqldump.exe
```

### "No se encuentra 7-Zip"

Instala 7-Zip o actualiza la ruta:
```json
"seven_zip_path": "C:\\Program Files\\7-Zip\\7z.exe"
```

### "Error de contraseña incorrecta"

- Asegúrate de usar la misma contraseña maestra
- Las contraseñas son case-sensitive

### "No se puede conectar al servidor MySQL"

- Verifica host y puerto
- Comprueba que el servidor esté accesible
- Revisa las credenciales MySQL
- Verifica firewall/reglas de red

### Los respaldos son muy grandes

- Usa compresión 7z (ya está activa)
- Considera respaldar solo bases específicas
- Activa `delete_sql_after_compress: true`

## 📈 Mejoras Futuras

Posibles mejoras a implementar:

- [ ] Programación automática (cron/tareas programadas)
- [ ] Notificaciones por email
- [ ] Respaldos incrementales
- [ ] Compresión paralela de múltiples servidores
- [ ] Exportación a almacenamiento en la nube
- [ ] Logs detallados
- [ ] Restauración desde la interfaz
- [ ] Validación de respaldos

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👨‍💻 Autor

Sistema de Respaldos MySQL - 2026

---

**¿Necesitas ayuda?** Revisa la sección de solución de problemas o abre un issue en el repositorio.
