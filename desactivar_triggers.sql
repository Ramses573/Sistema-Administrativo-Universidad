-- Desactivar todos los triggers de auditoría para usar solo el registro desde Python

DISABLE TRIGGER TR_Docentes_Insert ON Docentes;
DISABLE TRIGGER TR_Docentes_Update ON Docentes;
DISABLE TRIGGER TR_Docentes_Delete ON Docentes;

DISABLE TRIGGER TR_Cursos_Insert ON Cursos;
DISABLE TRIGGER TR_Cursos_Update ON Cursos;
DISABLE TRIGGER TR_Cursos_Delete ON Cursos;

DISABLE TRIGGER TR_Estudiantes_Insert ON Estudiantes;
DISABLE TRIGGER TR_Estudiantes_Update ON Estudiantes;
DISABLE TRIGGER TR_Estudiantes_Delete ON Estudiantes;

DISABLE TRIGGER TR_Programas_Insert ON Programas;
DISABLE TRIGGER TR_Programas_Update ON Programas;
DISABLE TRIGGER TR_Programas_Delete ON Programas;

DISABLE TRIGGER TR_Matriculas_Insert ON Matriculas;
DISABLE TRIGGER TR_Matriculas_Update ON Matriculas;
DISABLE TRIGGER TR_Matriculas_Delete ON Matriculas;

DISABLE TRIGGER tg_Auditoria_ASIG_I ON Asignacion_Docentes;
DISABLE TRIGGER tg_Auditoria_ASIG_U ON Asignacion_Docentes;
DISABLE TRIGGER tg_Auditoria_ASIG_D ON Asignacion_Docentes;

PRINT 'Todos los triggers de auditoría han sido desactivados.';
PRINT 'Ahora la auditoría se registrará solo desde Python con el usuario del login.';
