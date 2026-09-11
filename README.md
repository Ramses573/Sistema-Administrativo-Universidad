# Sistema Administrativo Universitario

Aplicacion de escritorio para gestionar la operacion academica de una universidad mediante Python, Tkinter y SQL Server.

## Funcionalidades

- Inicio de sesion y perfiles por rol.
- Mantenimiento de docentes, estudiantes, cursos y programas.
- Matricula de estudiantes.
- Registro y consulta de asistencias.
- Asignacion de docentes.
- Auditoria de operaciones.
- Validaciones y eliminacion logica de registros.

## Tecnologias

- Python 3 y Tkinter.
- SQL Server mediante `pyodbc`.
- Pillow para recursos graficos.

## Ejecucion

1. Instalar Python 3, SQL Server y el controlador ODBC.
2. Instalar dependencias con `pip install -r requirements.txt`.
3. Configurar `UNIVERSIDAD_CONNECTION_STRING` con una conexion local.
4. Ejecutar `python login.py`.

La configuracion de cada equipo debe proporcionarse mediante variables de entorno; no se incluyen contrasenas ni bases locales.
