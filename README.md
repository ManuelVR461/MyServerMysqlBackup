# 🗄️ Gestor de Respaldos MySQL - Interfaz Gráfica

Sistema moderno de respaldos MySQL con interfaz gráfica, múltiples servidores, encriptación de credenciales, seguimiento en tiempo real, tareas programadas y sistema de logs.

## 📋 Características

✨ **Interfaz Moderna**: Diseñada con CustomTkinter (modo oscuro/claro)  
🔐 **Seguridad**: Credenciales encriptadas con Fernet (AES)  
📊 **Progreso en Tiempo Real**: Barra de progreso individual por servidor  
🎯 **Multi-Servidor**: Gestiona múltiples servidores desde una sola interfaz  
💾 **Compresión 7z**: Máxima compresión de respaldos  
🕒 **Historial**: Muestra fecha y tamaño del último respaldo  
⚙️ **Configurable**: Cada servidor con su propia configuración  
🧹 **Auto-limpieza**: Elimina respaldos antiguos automáticamente  
⏰ **Tareas Programadas**: Respaldos automáticos a horas específicas  
📋 **Sistema de Logs**: Registro completo de errores y eventos  
🕐 **Reloj en Tiempo Real**: Visualiza hora y fecha del sistema  
✏️ **Gestión Completa**: Agregar, editar, duplicar y eliminar servidores desde la GUI

## 🚀 Instalación

### 1. Activar entorno virtual
```bash
# Ya está activado en este proyecto (.venv)
```

### 2. Las dependencias ya están instaladas:
- ✅ customtkinter
- ✅ cryptography
- ✅ pillow
- ✅ schedule

## 📁 Estructura del Proyecto

```
myserversbackup/
├── backup_manager.py             # Aplicación principal con GUI
├── encryption_manager.py         # Módulo de encriptación
├── logger.py                     # Sistema de logging
├── scheduled_tasks_window.py    # Ventana de tareas programadas
├── crear_config.py              # Script para crear configuración inicial
├── backup_mysql_remoto.py       # Script original de respaldo (referencia)
├── servidores.json              # Configuración encriptada (se crea)
├── scheduled_tasks.json         # Tareas programadas (se crea)
└── logs/                        # Carpeta de logs (se crea automáticamente)
    ├── errors.log               # Log de errores
    ├── backup_info.log          # Log de información
    └── Nombre_Servidor/         # Logs por servidor
        └── 2026-01.log          # Logs mensuales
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
┌─────────────────────────────────────────────────────────────────┐
│  🗄️ Gestor de Respaldos MySQL    🕒 15:30:45 | 02/01/2026      │
├─────────────────────────────────────────────────────────────────┤
│  [Cargar Config] [Nueva Config] [➕ Agregar Servidor]          │
│  [Actualizar] [📋 Ver Logs] [⏰ Tareas Programadas]            │
├─────────────────────────────────────────────────────────────────┤
│  Servidores Configurados                                        │
│  ┌───────────────────────────────────────────────────────────┐ │
│  │ ☑ Servidor Producción    [📋][✏️][🗑️][Respaldar]        │ │
│  │   192.168.1.100:3306                                      │ │
│  │   ████████████░░░░░░░░ 65%                                │ │
│  │   Estado: Comprimiendo...                                 │ │
│  │   Último: 01/01/2026 14:30 (523.4 MB)                    │ │
│  ├───────────────────────────────────────────────────────────┤ │
│  │ ☑ Servidor Desarrollo    [📋][✏️][🗑️][Respaldar]        │ │
│  │   localhost:3306                                          │ │
│  │   ████████████████████ 100%                               │ │
│  │   Estado: ✅ Completado                                   │ │
│  │   Último: 01/01/2026 12:15 (145.2 MB)                    │ │
│  └───────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│  [🚀 Respaldar Todos los Servidores]                           │
└─────────────────────────────────────────────────────────────────┘
```

### Funciones

#### Encabezado
- **Reloj Digital**: Hora y fecha en tiempo real (actualización cada segundo)
- **Cargar Config**: Cargar archivo JSON diferente
- **Nueva Config**: Instrucciones para crear nueva configuración
- **➕ Agregar Servidor**: Abrir formulario para agregar nuevo servidor
- **Actualizar**: Refrescar información de últimos respaldos
- **📋 Ver Logs**: Ver logs de errores y eventos
- **⏰ Tareas Programadas**: Configurar respaldos automáticos

#### Por Cada Servidor
- **Checkbox**: Habilitar/deshabilitar servidor
- **Nombre y Host**: Información del servidor
- **📋 Duplicar**: Crear copia del servidor para configuración rápida
- **✏️ Editar**: Modificar configuración del servidor
- **🗑️ Eliminar**: Eliminar servidor con confirmación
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

## ⏰ Tareas Programadas

### Configurar Respaldos Automáticos

1. **Abrir Ventana de Tareas**
   - Click en **"⏰ Tareas Programadas"** (botón morado)

2. **Crear Nueva Tarea**
   - Click en **"➕ Nueva Tarea"**
   - Configurar hora (formato 24h):
     - Hora: `02` (0-23)
     - Minutos: `30` (0-59)
     - Ejemplo: `02:30` = 2:30 AM, `14:30` = 2:30 PM
   - Seleccionar servidores a respaldar
   - Marcar **"Tarea habilitada"**
   - Click en **"Guardar"**

3. **Gestión de Tareas**
   - ✏️ Editar: Modificar hora o servidores
   - 🗑️ Eliminar: Eliminar tarea (con confirmación)
   - ☑️ Checkbox: Habilitar/deshabilitar sin eliminar

### Características del Scheduler

- ✅ Verifica la hora cada segundo
- ✅ Ejecuta respaldos automáticamente a la hora programada
- ✅ Funciona 24/7 mientras la app esté abierta
- ✅ Registra eventos en logs
- ✅ Solo respalda servidores habilitados
- ✅ Múltiples tareas diferentes
- ✅ Se guardan automáticamente en `scheduled_tasks.json`

### Ejemplo de Uso

**Respaldo diario a las 2:00 AM:**
```
Hora: 02:00
Servidores: ☑️ Producción, ☑️ Desarrollo
Habilitado: ☑️
```

**Respaldo cada 12 horas:**
- Tarea 1: `02:00` - Todos los servidores
- Tarea 2: `14:00` - Todos los servidores

## 📋 Sistema de Logs

### Estructura de Logs

```
logs/
├── errors.log              # Todos los errores
├── backup_info.log         # Información general
└── Servidor_Produccion/    # Logs por servidor
    └── 2026-01.log         # Log mensual
```

### Tipos de Logs

**Errores Categorizados:**
- `REQUISITOS` - Faltan herramientas (mysqldump, 7-Zip)
- `DIRECTORIO` - No se puede crear carpeta
- `MYSQLDUMP` - Error en exportación
- `MYSQLDUMP_EXEC` - Error de ejecución de mysqldump
- `COMPRESIÓN` - Error en 7-Zip
- `GENERAL` - Errores generales

**Información:**
- ✅ Respaldos exitosos con tamaño
- ⚠️ Advertencias
- ℹ️ Eventos informativos

### Ver Logs

1. **Desde la Interfaz**
   - Click en **"📋 Ver Logs"** (botón naranja)
   - Tab **"Errores Recientes"**: Últimos 50 errores
   - Tab **"Información General"**: Últimas 100 entradas
   - Botón **"🔄 Actualizar"**: Recargar logs
   - Botón **"📁 Abrir Carpeta Logs"**: Abrir explorador

2. **Manualmente**
   - Navegar a la carpeta `logs/`
   - Abrir con editor de texto

### Ejemplo de Log de Error

```
2026-01-02 15:30:45 | ERROR | [Servidor Producción] MYSQLDUMP_EXEC: Access denied for user 'root'@'localhost' | Detalles: Host: localhost:3306, DB: --all-databases
```

## ✏️ Gestión de Servidores

### Agregar Nuevo Servidor

1. Click en **"➕ Agregar Servidor"** (botón verde)
2. Llenar formulario:
   - Nombre del servidor
   - Host (IP o dominio)
   - Puerto (3306)
   - Usuario MySQL
   - Contraseña MySQL
   - Bases de datos (`--all-databases` o específicas)
   - Directorio de respaldo
   - Ruta de mysqldump.exe (botón 📁 para buscar)
   - Ruta de 7z.exe (botón 📁 para buscar)
   - Opciones: eliminar SQL, días de retención
   - Estado habilitado
3. Click en **"Guardar"**

### Editar Servidor

1. Click en **✏️** en el servidor deseado
2. Modificar campos necesarios
3. Click en **"Guardar"**
4. Los cambios se guardan automáticamente encriptados

### Duplicar Servidor

1. Click en **📋** en el servidor a duplicar
2. Se abre formulario con todos los datos copiados
3. El nombre tendrá "(Copia)" agregado
4. Modificar solo lo necesario (ej: host, directorio)
5. Click en **"Guardar"**

**Ventaja:** Configura 5 servidores similares en minutos

### Eliminar Servidor

1. Click en **🗑️** en el servidor deseado
2. Confirmar eliminación
3. El servidor se elimina de la configuración

## 🕐 Reloj en Tiempo Real

- Ubicado en la esquina superior derecha
- Formato: `🕒 15:30:45 | 02/01/2026`
- Actualización: Cada segundo
- Color: Azul destacado
- Útil para verificar hora de tareas programadas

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
schedule>=1.2.0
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

### "Unknown table 'COLUMN_STATISTICS' in information_schema"

✅ **Ya solucionado** - La aplicación incluye `--column-statistics=0` para compatibilidad con MySQL 5.7 y versiones anteriores.

### Los respaldos son muy grandes

- Usa compresión 7z (ya está activa)
- Considera respaldar solo bases específicas
- Activa `delete_sql_after_compress: true`

### Las tareas programadas no se ejecutan

- La aplicación debe estar abierta y en ejecución
- Verifica que la tarea esté habilitada (☑️)
- Revisa que los servidores estén habilitados
- Consulta los logs para ver si hay errores

### Ver logs de errores

1. Click en **"📋 Ver Logs"**
2. Revisar tab **"Errores Recientes"**
3. Los logs incluyen detalles completos del error

## 📈 Mejoras Futuras

Posibles mejoras a implementar:

- [x] Tareas programadas automáticas ✅
- [x] Sistema completo de logs ✅
- [x] Agregar/Editar/Duplicar/Eliminar servidores desde GUI ✅
- [x] Reloj en tiempo real ✅
- [ ] Notificaciones por email
- [ ] Respaldos incrementales
- [ ] Compresión paralela de múltiples servidores
- [ ] Exportación a almacenamiento en la nube
- [ ] Restauración desde la interfaz
- [ ] Validación de respaldos
- [ ] Estadísticas y gráficas de respaldos
- [ ] Exportar/Importar configuraciones

## 📄 Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.

## 👨‍💻 Autor

Sistema de Respaldos MySQL - 2026

---

**¿Necesitas ayuda?** Revisa la sección de solución de problemas o abre un issue en el repositorio.
