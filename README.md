# Sistema Administrativo Universitario

**Aplicación de escritorio para coordinar la operación académica de una universidad.** Centraliza los registros de estudiantes y docentes, la oferta académica, las matrículas, la asistencia y la consulta de auditoría.

## Qué problema resuelve

Si la matrícula, las asignaciones docentes y la asistencia se llevan en archivos separados, cuesta saber quién está matriculado, quién imparte cada curso y qué cambios se hicieron. El sistema reúne esas tareas en una interfaz común y guarda la información en SQL Server.

## Cómo funciona la gestión universitaria

1. **Entrar según el rol.** La aplicación inicia sesión contra SQL Server y muestra opciones según el perfil de acceso.
2. **Preparar la oferta académica.** Desde los módulos de mantenimiento se gestionan estudiantes, docentes, cursos y programas. El módulo de asignación vincula un docente con un curso o programa durante un período.
3. **Matricular estudiantes.** El operador selecciona al estudiante y la oferta académica, revisa los datos y guarda la matrícula. Después puede consultar o actualizar su estado.
4. **Registrar asistencia.** Se elige el curso y la fecha, se carga la lista de estudiantes matriculados y se marca a cada persona como presente, ausente o con tardanza. Se puede guardar toda la lista y generar una planilla.
5. **Consultar la auditoría.** El centro de auditoría permite filtrar registros de operaciones, ver quién hizo un cambio y cuándo se registró.

[Asignación docente](asigdocentes.py) · [Matrícula](matriculas.py) · [Asistencia](asistencias.py) · [Auditoría](auditoria.py)

## Capturas

| Asignación de docentes | Control de asistencia |
| --- | --- |
| ![Formulario y listado de asignaciones docentes por curso y período](docs/capturas/asignacion-docente.png) | ![Lista de estudiantes y estados de asistencia por curso y fecha](docs/capturas/asistencias.png) |

Capturas de los módulos Tkinter con datos ficticios cargados en la interfaz para la demostración.

## Mi aporte · Ramses573

Publiqué la implementación inicial del proyecto, que integra los formularios de escritorio, la persistencia en SQL Server mediante pyodbc y los módulos de gestión académica. El historial público parte de una sola entrega, por lo que los enlaces siguientes permiten revisar la implementación sin adjudicar autoría individual a cada módulo.

- [Menú y gestión de registros académicos](menu_principal.py)
- [Validaciones reutilizadas por los módulos](validaciones.py)
- [Publicación inicial del código](https://github.com/Ramses573/Sistema-Administrativo-Universidad/commit/ad9d744)

## Tecnología

Python 3 y Tkinter para la interfaz, SQL Server y pyodbc para persistencia, Pillow para imágenes y tkcalendar para la selección de fechas.

## Ejecución local

1. Instala Python 3, SQL Server y un controlador ODBC para SQL Server. Necesitas una base de desarrollo con el esquema que utilizan los módulos.
2. Instala las dependencias desde la raíz del repositorio con `python -m pip install -r requirements.txt tkcalendar`.
3. Configura `UNIVERSIDAD_CONNECTION_STRING` para tu entorno local. Consulta [.env.example](.env.example) como referencia.
4. Ejecuta `python login.py`.
