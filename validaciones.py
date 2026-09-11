"""
Módulo de validaciones para el sistema de matrículas
"""

import pyodbc
from datetime import date, datetime
import re


class Validaciones:
    def __init__(self, conexion_string):
        self.conexion_string = conexion_string
    
    def conectar(self):
        try:
            conn = pyodbc.connect(self.conexion_string)
            return conn
        except Exception as e:
            print(f"Error de conexión: {e}")
            return None
    
    # ========== VALIDACIONES BÁSICAS ==========
    
    def validar_campo_obligatorio(self, valor, nombre_campo):
        """Valida que un campo no esté vacío"""
        if not valor or str(valor).strip() == "":
            return False, f"El campo '{nombre_campo}' es obligatorio"
        return True, ""
    
    def validar_formato_fecha(self, fecha_str):
        """Valida el formato de fecha YYYY-MM-DD"""
        if not fecha_str:
            return False, "La fecha es obligatoria"
        
        try:
            datetime.strptime(fecha_str, "%Y-%m-%d")
            return True, ""
        except ValueError:
            return False, "Formato de fecha inválido. Use YYYY-MM-DD"
    
    def validar_fecha_no_anterior(self, fecha_str, permitir_hoy=True):
        """Valida que la fecha no sea anterior a hoy"""
        try:
            fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
            hoy = date.today()
            
            if permitir_hoy:
                if fecha < hoy:
                    return False, "La fecha no puede ser anterior a hoy"
            else:
                if fecha <= hoy:
                    return False, "La fecha debe ser posterior a hoy"
            
            return True, ""
        except ValueError:
            return False, "Formato de fecha inválido"
    
    def validar_fecha_rango(self, fecha_str, fecha_min=None, fecha_max=None):
        """Valida que la fecha esté dentro de un rango"""
        try:
            fecha = datetime.strptime(fecha_str, "%Y-%m-%d").date()
            
            if fecha_min and fecha < fecha_min:
                return False, f"La fecha no puede ser anterior a {fecha_min}"
            
            if fecha_max and fecha > fecha_max:
                return False, f"La fecha no puede ser posterior a {fecha_max}"
            
            return True, ""
        except ValueError:
            return False, "Formato de fecha inválido"
    
    def validar_email(self, email):
        """Valida el formato de correo electrónico"""
        if not email:
            return True, ""  # Email es opcional
        
        patron = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(patron, email):
            return True, ""
        return False, "Formato de correo electrónico inválido"
    
    def validar_telefono(self, telefono):
        """
        Valida el formato de teléfono para Costa Rica
        Acepta: 8XXXX-XXXX, 2XXXX-XXXX, 6XXXX-XXXX, 7XXXX-XXXX (con o sin guión)
        """
        if not telefono:
            return True, ""  # Teléfono es opcional
        
        # Eliminar espacios, guiones y paréntesis
        telefono_limpio = re.sub(r'[\s\-\(\)]', '', telefono)
        
        # Validar que solo contenga dígitos
        if not telefono_limpio.isdigit():
            return False, "El teléfono solo debe contener números"
        
        # Validar que tenga exactamente 8 dígitos (formato Costa Rica)
        if len(telefono_limpio) != 8:
            return False, "El teléfono debe tener exactamente 8 dígitos"
        
        # Validar que comience con 2, 6, 7 u 8 (formato válido en Costa Rica)
        primer_digito = telefono_limpio[0]
        if primer_digito not in ['2', '6', '7', '8']:
            return False, "El teléfono debe comenzar con 2, 6, 7 u 8 (formato Costa Rica)"
        
        return True, ""
    
    def validar_carne(self, carne):
        """Valida el formato de carné de estudiante"""
        if not carne:
            return False, "El carné es obligatorio"
        
        # Ajusta este patrón según el formato de tu institución
        # Ejemplo: 2024-001 o A12345
        if len(carne) < 4:
            return False, "El carné debe tener al menos 4 caracteres"
        
        return True, ""
    
    def validar_codigo(self, codigo):
        """Valida el formato de código de curso/programa"""
        if not codigo:
            return False, "El código es obligatorio"
        
        if len(codigo) < 3:
            return False, "El código debe tener al menos 3 caracteres"
        
        # Solo letras, números y guiones
        if not re.match(r'^[A-Za-z0-9\-]+$', codigo):
            return False, "El código solo puede contener letras, números y guiones"
        
        return True, ""
    
    # ========== VALIDACIONES DE BASE DE DATOS ==========
    
    def validar_estudiante_existe(self, id_estudiante):
        """Verifica que el estudiante exista en la BD"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT COUNT(*) FROM Estudiantes 
                    WHERE ID = ? AND (Estado != 'Eliminado' OR Estado IS NULL)
                """, (id_estudiante,))
                resultado = cursor.fetchone()[0]
                conn.close()
                
                if resultado > 0:
                    return True, ""
                return False, "El estudiante no existe o fue eliminado"
        except Exception as e:
            return False, f"Error al verificar estudiante: {e}"
    
    def validar_curso_existe(self, id_curso):
        """Verifica que el curso exista en la BD"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT COUNT(*) FROM Cursos 
                    WHERE ID = ? AND (Estado != 'Eliminado' OR Estado IS NULL)
                """, (id_curso,))
                resultado = cursor.fetchone()[0]
                conn.close()
                
                if resultado > 0:
                    return True, ""
                return False, "El curso no existe o fue eliminado"
        except Exception as e:
            return False, f"Error al verificar curso: {e}"
    
    def validar_programa_existe(self, id_programa):
        """Verifica que el programa exista en la BD"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT COUNT(*) FROM Programas 
                    WHERE ID = ? AND (Estado != 'Eliminado' OR Estado IS NULL)
                """, (id_programa,))
                resultado = cursor.fetchone()[0]
                conn.close()
                
                if resultado > 0:
                    return True, ""
                return False, "El programa no existe o fue eliminado"
        except Exception as e:
            return False, f"Error al verificar programa: {e}"
    
    def validar_docente_existe(self, id_docente):
        """Verifica que el docente exista en la BD"""
        if not id_docente:
            return True, ""  # Docente es opcional
        
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT COUNT(*) FROM Docentes 
                    WHERE ID = ? AND (Estado != 'Eliminado' OR Estado IS NULL)
                """, (id_docente,))
                resultado = cursor.fetchone()[0]
                conn.close()
                
                if resultado > 0:
                    return True, ""
                return False, "El docente no existe o fue eliminado"
        except Exception as e:
            return False, f"Error al verificar docente: {e}"
    
    def validar_matricula_duplicada(self, id_estudiante, id_curso, tipo_curso="CURSO", id_matricula_actual=None):
        """Verifica que no exista una matrícula duplicada"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                if id_matricula_actual:
                    cursor.execute("""
                        SELECT COUNT(*) FROM Matriculas 
                        WHERE ID_Estudiante = ? AND ID_Curso = ? AND Tipo_Curso_Programa = ? AND ID != ?
                        AND (Estado != 'Eliminado' OR Estado IS NULL)
                    """, (id_estudiante, id_curso, tipo_curso, id_matricula_actual))
                else:
                    cursor.execute("""
                        SELECT COUNT(*) FROM Matriculas 
                        WHERE ID_Estudiante = ? AND ID_Curso = ? AND Tipo_Curso_Programa = ?
                        AND (Estado != 'Eliminado' OR Estado IS NULL)
                    """, (id_estudiante, id_curso, tipo_curso))
                
                resultado = cursor.fetchone()[0]
                conn.close()
                
                if resultado > 0:
                    return False, "Este estudiante ya está matriculado en este curso/programa"
                return True, ""
        except Exception as e:
            return False, f"Error al verificar duplicado: {e}"
    
    def validar_carne_unico(self, carne, id_estudiante_actual=None):
        """Verifica que el carné no esté duplicado"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                if id_estudiante_actual:
                    cursor.execute("""
                        SELECT COUNT(*) FROM Estudiantes 
                        WHERE Carne = ? AND ID != ?
                        AND (Estado != 'Eliminado' OR Estado IS NULL)
                    """, (carne, id_estudiante_actual))
                else:
                    cursor.execute("""
                        SELECT COUNT(*) FROM Estudiantes 
                        WHERE Carne = ?
                        AND (Estado != 'Eliminado' OR Estado IS NULL)
                    """, (carne,))
                
                resultado = cursor.fetchone()[0]
                conn.close()
                
                if resultado > 0:
                    return False, "Este carné ya está registrado"
                return True, ""
        except Exception as e:
            return False, f"Error al verificar carné: {e}"
    
    def validar_codigo_curso_unico(self, codigo, id_curso_actual=None):
        """Verifica que el código de curso no esté duplicado"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                if id_curso_actual:
                    cursor.execute("""
                        SELECT COUNT(*) FROM Cursos 
                        WHERE Codigo = ? AND ID != ?
                        AND (Estado != 'Eliminado' OR Estado IS NULL)
                    """, (codigo, id_curso_actual))
                else:
                    cursor.execute("""
                        SELECT COUNT(*) FROM Cursos 
                        WHERE Codigo = ?
                        AND (Estado != 'Eliminado' OR Estado IS NULL)
                    """, (codigo,))
                
                resultado = cursor.fetchone()[0]
                conn.close()
                
                if resultado > 0:
                    return False, "Este código de curso ya existe"
                return True, ""
        except Exception as e:
            return False, f"Error al verificar código: {e}"
    
    # ========== VALIDACIONES DE ESTADO ==========
    
    def validar_estudiante_activo(self, id_estudiante):
        """Verifica que el estudiante esté activo"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT Estado FROM Estudiantes WHERE ID = ?
                """, (id_estudiante,))
                resultado = cursor.fetchone()
                conn.close()
                
                if not resultado:
                    return False, "El estudiante no existe"
                
                estado = resultado[0]
                if estado and estado.lower() in ['inactivo', 'suspendido', 'eliminado']:
                    return False, f"El estudiante está {estado}. No se puede matricular"
                
                return True, ""
        except Exception as e:
            return False, f"Error al verificar estado del estudiante: {e}"
    
    def validar_curso_activo(self, id_curso):
        """Verifica que el curso esté activo y abierto"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT Estado FROM Cursos WHERE ID = ?
                """, (id_curso,))
                resultado = cursor.fetchone()
                conn.close()
                
                if not resultado:
                    return False, "El curso no existe"
                
                estado = resultado[0]
                if estado and estado.lower() in ['cerrado', 'inactivo', 'eliminado', 'finalizado']:
                    return False, f"El curso está {estado}. No se puede matricular"
                
                return True, ""
        except Exception as e:
            return False, f"Error al verificar estado del curso: {e}"
    
    def validar_programa_activo(self, id_programa):
        """Verifica que el programa esté activo"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT Estado FROM Programas WHERE ID = ?
                """, (id_programa,))
                resultado = cursor.fetchone()
                conn.close()
                
                if not resultado:
                    return False, "El programa no existe"
                
                estado = resultado[0]
                if estado and estado.lower() in ['cerrado', 'inactivo', 'eliminado']:
                    return False, f"El programa está {estado}. No se puede matricular"
                
                return True, ""
        except Exception as e:
            return False, f"Error al verificar estado del programa: {e}"
    
    # ========== VALIDACIONES DE CUPO ==========
    
    def validar_cupo_disponible(self, id_curso):
        """Verifica que el curso tenga cupo disponible"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                # Obtener capacidad máxima del curso
                cursor.execute("""
                    SELECT Capacidad FROM Cursos WHERE ID = ?
                """, (id_curso,))
                resultado = cursor.fetchone()
                
                if not resultado or not resultado[0]:
                    conn.close()
                    return True, ""  # Si no tiene capacidad definida, permitir
                
                capacidad = resultado[0]
                
                # Contar matriculados activos
                cursor.execute("""
                    SELECT COUNT(*) FROM Matriculas 
                    WHERE ID_Curso = ? 
                    AND Estado IN ('Activa', 'Pendiente')
                """, (id_curso,))
                matriculados = cursor.fetchone()[0]
                conn.close()
                
                if matriculados >= capacidad:
                    return False, f"El curso está lleno. Capacidad: {capacidad}, Matriculados: {matriculados}"
                
                cupos_disponibles = capacidad - matriculados
                return True, f"Cupos disponibles: {cupos_disponibles}"
        except Exception as e:
            return True, ""  # Si hay error, permitir (la tabla puede no tener el campo)
    
    def obtener_cupos_disponibles(self, id_curso):
        """Obtiene la cantidad de cupos disponibles en un curso"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT Capacidad FROM Cursos WHERE ID = ?
                """, (id_curso,))
                resultado = cursor.fetchone()
                
                if not resultado or not resultado[0]:
                    conn.close()
                    return -1  # Sin límite
                
                capacidad = resultado[0]
                
                cursor.execute("""
                    SELECT COUNT(*) FROM Matriculas 
                    WHERE ID_Curso = ? 
                    AND Estado IN ('Activa', 'Pendiente')
                """, (id_curso,))
                matriculados = cursor.fetchone()[0]
                conn.close()
                
                return capacidad - matriculados
        except Exception as e:
            return -1
    
    # ========== VALIDACIONES DE PRERREQUISITOS ==========
    
    def validar_prerrequisitos(self, id_estudiante, id_curso):
        """Verifica que el estudiante cumpla los prerrequisitos del curso"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                # Verificar si la tabla de prerrequisitos existe
                cursor.execute("""
                    SELECT COUNT(*) 
                    FROM INFORMATION_SCHEMA.TABLES 
                    WHERE TABLE_NAME = 'Prerrequisitos'
                """)
                if cursor.fetchone()[0] == 0:
                    conn.close()
                    return True, ""  # No hay tabla de prerrequisitos
                
                # Obtener prerrequisitos del curso
                cursor.execute("""
                    SELECT ID_Curso_Requerido FROM Prerrequisitos WHERE ID_Curso = ?
                """, (id_curso,))
                prerrequisitos = cursor.fetchall()
                
                if not prerrequisitos:
                    conn.close()
                    return True, ""  # No tiene prerrequisitos
                
                # Verificar que el estudiante haya completado los prerrequisitos
                cursos_faltantes = []
                for prereq in prerrequisitos:
                    id_curso_req = prereq[0]
                    
                    cursor.execute("""
                        SELECT COUNT(*) FROM Matriculas 
                        WHERE ID_Estudiante = ? AND ID_Curso = ? AND Estado = 'Completada'
                    """, (id_estudiante, id_curso_req))
                    
                    if cursor.fetchone()[0] == 0:
                        # Obtener nombre del curso faltante
                        cursor.execute("SELECT Nombre FROM Cursos WHERE ID = ?", (id_curso_req,))
                        nombre = cursor.fetchone()
                        if nombre:
                            cursos_faltantes.append(nombre[0])
                
                conn.close()
                
                if cursos_faltantes:
                    return False, f"Prerrequisitos faltantes: {', '.join(cursos_faltantes)}"
                
                return True, ""
        except Exception as e:
            return True, ""  # Si hay error, permitir
    
    # ========== VALIDACIONES DE LÍMITES ==========
    
    def validar_limite_cursos_estudiante(self, id_estudiante, limite=8):
        """Verifica que el estudiante no exceda el límite de cursos activos"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT COUNT(*) FROM Matriculas 
                    WHERE ID_Estudiante = ? AND Estado = 'Activa'
                """, (id_estudiante,))
                cursos_activos = cursor.fetchone()[0]
                conn.close()
                
                if cursos_activos >= limite:
                    return False, f"El estudiante ya tiene {cursos_activos} cursos activos. Límite: {limite}"
                
                return True, f"Cursos activos: {cursos_activos}/{limite}"
        except Exception as e:
            return True, ""
    
    def validar_limite_estudiantes_docente(self, id_docente, limite=100):
        """Verifica que el docente no exceda el límite de estudiantes"""
        if not id_docente:
            return True, ""
        
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT COUNT(*) FROM Matriculas 
                    WHERE ID_Docente = ? AND Estado = 'Activa'
                """, (id_docente,))
                estudiantes = cursor.fetchone()[0]
                conn.close()
                
                if estudiantes >= limite:
                    return False, f"El docente ya tiene {estudiantes} estudiantes asignados. Límite: {limite}"
                
                return True, ""
        except Exception as e:
            return True, ""
    
    # ========== VALIDACIÓN COMPLETA DE MATRÍCULA ==========
    
    def validar_matricula_completa(self, id_estudiante, id_curso, id_docente, fecha, tipo_curso="CURSO", id_matricula_actual=None):
        """
        Ejecuta todas las validaciones necesarias para una matrícula
        Retorna: (es_valido, lista_errores, lista_advertencias)
        """
        errores = []
        advertencias = []
        
        # 1. Validar campos obligatorios
        if not id_estudiante:
            errores.append("Debe seleccionar un estudiante")
        
        if not id_curso:
            errores.append("Debe seleccionar un curso/programa")
        
        # 2. Validar fecha
        valido, msg = self.validar_formato_fecha(fecha)
        if not valido:
            errores.append(msg)
        else:
            valido, msg = self.validar_fecha_no_anterior(fecha)
            if not valido and not id_matricula_actual:  # Solo para nuevas matrículas
                errores.append(msg)
        
        # Si hay errores básicos, no continuar
        if errores:
            return False, errores, advertencias
        
        # 3. Validar existencia en BD
        valido, msg = self.validar_estudiante_existe(id_estudiante)
        if not valido:
            errores.append(msg)
        
        if tipo_curso == "CURSO":
            valido, msg = self.validar_curso_existe(id_curso)
        else:
            valido, msg = self.validar_programa_existe(id_curso)
        if not valido:
            errores.append(msg)
        
        valido, msg = self.validar_docente_existe(id_docente)
        if not valido:
            errores.append(msg)
        
        # 4. Validar duplicados
        valido, msg = self.validar_matricula_duplicada(id_estudiante, id_curso, tipo_curso, id_matricula_actual)
        if not valido:
            errores.append(msg)
        
        # 5. Validar estados
        valido, msg = self.validar_estudiante_activo(id_estudiante)
        if not valido:
            errores.append(msg)
        
        if tipo_curso == "CURSO":
            valido, msg = self.validar_curso_activo(id_curso)
        else:
            valido, msg = self.validar_programa_activo(id_curso)
        if not valido:
            errores.append(msg)
        
        # 6. Validar cupo (solo advertencia si está casi lleno)
        valido, msg = self.validar_cupo_disponible(id_curso)
        if not valido:
            errores.append(msg)
        elif msg:
            advertencias.append(msg)
        
        # 7. Validar prerrequisitos
        valido, msg = self.validar_prerrequisitos(id_estudiante, id_curso)
        if not valido:
            errores.append(msg)
        
        # 8. Validar límite de cursos
        valido, msg = self.validar_limite_cursos_estudiante(id_estudiante)
        if not valido:
            advertencias.append(msg)  # Como advertencia, no error
        
        # Resultado final
        es_valido = len(errores) == 0
        return es_valido, errores, advertencias
    
    # ========== VALIDACIÓN COMPLETA DE ESTUDIANTE ==========
    
    def validar_estudiante_completo(self, carne, nombre, correo, telefono, id_estudiante_actual=None):
        """
        Ejecuta todas las validaciones para un estudiante
        Retorna: (es_valido, lista_errores)
        """
        errores = []
        
        # Validar carné
        valido, msg = self.validar_carne(carne)
        if not valido:
            errores.append(msg)
        else:
            valido, msg = self.validar_carne_unico(carne, id_estudiante_actual)
            if not valido:
                errores.append(msg)
        
        # Validar nombre
        valido, msg = self.validar_campo_obligatorio(nombre, "Nombre")
        if not valido:
            errores.append(msg)
        
        # Validar correo
        valido, msg = self.validar_email(correo)
        if not valido:
            errores.append(msg)
        
        # Validar teléfono
        valido, msg = self.validar_telefono(telefono)
        if not valido:
            errores.append(msg)
        
        es_valido = len(errores) == 0
        return es_valido, errores
    
    # ========== VALIDACIÓN COMPLETA DE CURSO ==========
    
    def validar_curso_completo(self, codigo, nombre, id_curso_actual=None):
        """
        Ejecuta todas las validaciones para un curso
        Retorna: (es_valido, lista_errores)
        """
        errores = []
        
        # Validar código
        valido, msg = self.validar_codigo(codigo)
        if not valido:
            errores.append(msg)
        else:
            valido, msg = self.validar_codigo_curso_unico(codigo, id_curso_actual)
            if not valido:
                errores.append(msg)
        
        # Validar nombre
        valido, msg = self.validar_campo_obligatorio(nombre, "Nombre")
        if not valido:
            errores.append(msg)
        
        es_valido = len(errores) == 0
        return es_valido, errores

    # ========== VALIDACIONES DE ASISTENCIA ==========
    
    def validar_guardado_asistencia(self, fecha_str, id_curso, registros):
        """
        Ejecuta todas las validaciones antes de guardar la asistencia masiva
        Retorna: (es_valido, lista_errores, resumen_estadistico)
        """
        errores = []
        resumen = ""

        # 1. Validar curso seleccionado
        if not id_curso:
            errores.append("Debe seleccionar un curso o programa válido.")

        # 2. Validar formato de fecha y que NO sea futura
        valido, msg = self.validar_formato_fecha(fecha_str)
        if not valido:
            errores.append(msg)
        else:
            try:
                fecha_obj = datetime.strptime(fecha_str, "%Y-%m-%d").date()
                if fecha_obj > date.today():
                    errores.append("No se puede registrar asistencia para fechas futuras.")
            except ValueError:
                pass # Ya atajado por validar_formato_fecha

        # 3. Validar que la tabla no esté vacía
        if not registros:
            errores.append("No hay alumnos en la lista para guardar la asistencia.")

        # Generar estadística si no hay errores graves
        if not errores:
            conteo = {"Presente": 0, "Ausente": 0, "Tardanza": 0, "Justificado": 0}
            for estado in registros: # Asume que 'registros' es una lista de estados (Strings)
                if estado in conteo:
                    conteo[estado] += 1
            
            resumen = f"Resumen de la lista para la fecha {fecha_str}:\n"
            resumen += f"🟢 Presentes: {conteo['Presente']}\n"
            resumen += f"🔴 Ausentes: {conteo['Ausente']}\n"
            resumen += f"🟡 Tardanzas: {conteo['Tardanza']}\n"
            resumen += f"🔵 Justificados: {conteo['Justificado']}\n\n"
            resumen += "¿Desea proceder a guardar los datos en el sistema?"

        es_valido = len(errores) == 0
        return es_valido, errores, resumen

    def validar_identificacion_unica(self, identificacion, id_docente_actual=None):
        """Verifica que la identificación del docente no esté duplicada"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                if id_docente_actual:
                    cursor.execute("""
                        SELECT COUNT(*) FROM Docentes 
                        WHERE Identificacion = ? AND ID != ?
                        AND (Estado != 'Eliminado' OR Estado IS NULL)
                    """, (identificacion, id_docente_actual))
                else:
                    cursor.execute("""
                        SELECT COUNT(*) FROM Docentes 
                        WHERE Identificacion = ?
                        AND (Estado != 'Eliminado' OR Estado IS NULL)
                    """, (identificacion,))
                
                resultado = cursor.fetchone()[0]
                conn.close()
                
                if resultado > 0:
                    return False, "Esta identificación ya está registrada"
                return True, ""
        except Exception as e:
            return False, f"Error al verificar identificación: {e}"

    def validar_docente_completo(self, identificacion, nombre, correo, telefono, id_docente_actual=None):
        """
        Ejecuta todas las validaciones para un docente
        Retorna: (es_valido, lista_errores)
        """
        errores = []
        
        # Validar identificación
        valido, msg = self.validar_campo_obligatorio(identificacion, "Identificación")
        if not valido:
            errores.append(msg)
        else:
            valido, msg = self.validar_identificacion_unica(identificacion, id_docente_actual)
            if not valido:
                errores.append(msg)
        
        # Validar nombre
        valido, msg = self.validar_campo_obligatorio(nombre, "Nombre")
        if not valido:
            errores.append(msg)
        
        # Validar correo
        valido, msg = self.validar_email(correo)
        if not valido:
            errores.append(msg)
        
        # Validar teléfono
        valido, msg = self.validar_telefono(telefono)
        if not valido:
            errores.append(msg)
        
        es_valido = len(errores) == 0
        return es_valido, errores
    
    # ========== AUDITORÍA CENTRALIZADA ==========
    
    def registrar_auditoria(self, conn, tabla, id_registro, operacion, usuario):
        """
        Registra una operación en la tabla de auditoría
        
        Args:
            conn: Conexión a la BD
            tabla: Código de tabla (DOC, MAT, EST, CUR, PRO, ASI, etc.)
            id_registro: ID del registro afectado
            operacion: INS, UPD, DEL
            usuario: Usuario que realizó la operación
        
        Returns:
            True si se registró exitosamente, False en caso contrario
        """
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Auditoria (Tabla, ID_Registro, Operacion, Usuario, Fecha, Hora)
                VALUES (?, ?, ?, ?, GETDATE(), GETDATE())
            """, (tabla, id_registro, operacion, usuario))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error registrando auditoría: {e}")
            return False