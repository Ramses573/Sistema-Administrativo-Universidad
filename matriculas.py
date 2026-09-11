import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyodbc
from datetime import date, datetime
import calendar
from validaciones import Validaciones
import json


class SelectorFecha:
    """Selector de fecha con calendario visual"""
    
    def __init__(self, parent, variable, fecha_minima=None):
        self.parent = parent
        self.variable = variable
        self.fecha_minima = fecha_minima or date.today()
        self.fecha_actual = date.today()
        self.mes_mostrado = self.fecha_actual.month
        self.anio_mostrado = self.fecha_actual.year
        
    def abrir_calendario(self):
        self.ventana = tk.Toplevel(self.parent)
        self.ventana.title("Seleccionar fecha")
        self.ventana.geometry("350x320")
        self.ventana.resizable(False, False)
        self.ventana.transient(self.parent)
        self.ventana.grab_set()
        
        # Centrar ventana
        self.ventana.update_idletasks()
        x = (self.ventana.winfo_screenwidth() - 350) // 2
        y = (self.ventana.winfo_screenheight() - 320) // 2
        self.ventana.geometry(f"350x320+{x}+{y}")
        
        self.crear_calendario()
    
    def crear_calendario(self):
        # Frame navegación
        frame_nav = tk.Frame(self.ventana, bg="#f0f0f0")
        frame_nav.pack(fill="x", pady=10)
        
        tk.Button(
            frame_nav, text="◄", font=("Arial", 12, "bold"),
            width=3, command=self.mes_anterior
        ).pack(side="left", padx=20)
        
        self.label_mes = tk.Label(
            frame_nav,
            text=self.obtener_nombre_mes(),
            font=("Arial", 14, "bold"),
            bg="#f0f0f0"
        )
        self.label_mes.pack(side="left", expand=True)
        
        tk.Button(
            frame_nav, text="►", font=("Arial", 12, "bold"),
            width=3, command=self.mes_siguiente
        ).pack(side="right", padx=20)
        
        # Frame días
        self.frame_dias = tk.Frame(self.ventana, bg="#f0f0f0")
        self.frame_dias.pack(pady=5)
        
        self.mostrar_dias()
        
        # Frame botones
        frame_botones = tk.Frame(self.ventana, bg="#f0f0f0")
        frame_botones.pack(pady=15)
        
        tk.Button(
            frame_botones, text="Hoy", width=10,
            font=("Arial", 10), command=self.seleccionar_hoy
        ).pack(side="left", padx=10)
        
        tk.Button(
            frame_botones, text="Limpiar", width=10,
            font=("Arial", 10), command=self.limpiar
        ).pack(side="left", padx=10)
        
        tk.Button(
            frame_botones, text="Cerrar", width=10,
            font=("Arial", 10), command=self.ventana.destroy
        ).pack(side="left", padx=10)
    
    def obtener_nombre_mes(self):
        meses = [
            "", "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"
        ]
        return f"{meses[self.mes_mostrado]} {self.anio_mostrado}"
    
    def mostrar_dias(self):
        # Limpiar frame
        for widget in self.frame_dias.winfo_children():
            widget.destroy()
        
        # Encabezados días
        dias_semana = ["Lu", "Ma", "Mi", "Ju", "Vi", "Sa", "Do"]
        for i, dia in enumerate(dias_semana):
            tk.Label(
                self.frame_dias, text=dia,
                font=("Arial", 10, "bold"),
                width=5, bg="#f0f0f0"
            ).grid(row=0, column=i, pady=5)
        
        # Obtener calendario del mes
        cal = calendar.Calendar(firstweekday=0)
        dias_mes = cal.monthdayscalendar(self.anio_mostrado, self.mes_mostrado)
        
        for fila, semana in enumerate(dias_mes):
            for col, dia in enumerate(semana):
                if dia == 0:
                    tk.Label(
                        self.frame_dias, text="",
                        width=5, bg="#f0f0f0"
                    ).grid(row=fila+1, column=col)
                else:
                    fecha_dia = date(self.anio_mostrado, self.mes_mostrado, dia)
                    
                    # Verificar si la fecha es válida (no anterior a fecha mínima)
                    if fecha_dia < self.fecha_minima:
                        # Día deshabilitado (gris)
                        btn = tk.Button(
                            self.frame_dias, text=str(dia),
                            width=5, font=("Arial", 10),
                            bg="#cccccc", fg="#888888",
                            state="disabled"
                        )
                    elif fecha_dia == self.fecha_actual:
                        # Día actual (resaltado)
                        btn = tk.Button(
                            self.frame_dias, text=str(dia),
                            width=5, font=("Arial", 10, "bold"),
                            bg="#4a4a6a", fg="white",
                            command=lambda d=dia: self.seleccionar_dia(d)
                        )
                    else:
                        # Día normal
                        btn = tk.Button(
                            self.frame_dias, text=str(dia),
                            width=5, font=("Arial", 10),
                            bg="#e0e0e0",
                            command=lambda d=dia: self.seleccionar_dia(d)
                        )
                    
                    btn.grid(row=fila+1, column=col, pady=2)
    
    def mes_anterior(self):
        if self.mes_mostrado == 1:
            self.mes_mostrado = 12
            self.anio_mostrado -= 1
        else:
            self.mes_mostrado -= 1
        
        self.label_mes.config(text=self.obtener_nombre_mes())
        self.mostrar_dias()
    
    def mes_siguiente(self):
        if self.mes_mostrado == 12:
            self.mes_mostrado = 1
            self.anio_mostrado += 1
        else:
            self.mes_mostrado += 1
        
        self.label_mes.config(text=self.obtener_nombre_mes())
        self.mostrar_dias()
    
    def seleccionar_dia(self, dia):
        fecha_seleccionada = date(self.anio_mostrado, self.mes_mostrado, dia)
        
        if fecha_seleccionada < self.fecha_minima:
            messagebox.showwarning("Fecha inválida", "No puede seleccionar una fecha anterior a hoy")
            return
        
        self.variable.set(fecha_seleccionada.strftime("%Y-%m-%d"))
        self.ventana.destroy()
    
    def seleccionar_hoy(self):
        self.variable.set(date.today().strftime("%Y-%m-%d"))
        self.ventana.destroy()
    
    def limpiar(self):
        self.variable.set("")


class Matriculas:
    def __init__(self, frame_contenido, conexion_string, usuario="Sistema"):
        self.frame_contenido = frame_contenido
        self.conexion_string = conexion_string
        self.usuario = usuario

        self.validador = Validaciones(conexion_string)

        # Variables para el formulario
        self.var_estudiante = tk.StringVar()
        self.var_curso_programa = tk.StringVar()
        self.var_docente = tk.StringVar()
        self.var_fecha = tk.StringVar()
        self.var_estado = tk.StringVar()
        
        # Datos para los ComboBox
        self.estudiantes_data = []
        self.cursos_programas_data = []
        self.cursos_data = []
        self.docentes_data = []
        
        # Verificar conexión al iniciar
        self.conexion_exitosa = self.verificar_conexion()
        
        self.crear_interfaz()
    
    # ========== AUDITORÍA ==========
    def registrar_auditoria(self, conn, tabla, accion, id_registro):
        """Registra cambios en la tabla de auditoría"""
        print(f"DEBUG: Usuario siendo registrado = {self.usuario}")
        print(f"DEBUG: Acción = {accion}")
        cursor = None
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Auditoria (Tabla, ID_Registro, Operacion, Usuario, Fecha, Hora)
                VALUES (?, ?, ?, ?, GETDATE(), GETDATE())
            """, (
                tabla,
                id_registro,
                accion,
                self.usuario
            ))
        except Exception as e:
            print(f"Error en auditoría: {e}")
            raise
        finally:
            if cursor:
                try:
                    cursor.close()
                except:
                    pass

    # ========== CONEXIÓN ==========
    def conectar(self):
        try:
            conn = pyodbc.connect(self.conexion_string)
            return conn
        except Exception as e:
            messagebox.showerror("Error de conexión", f"No se pudo conectar:\n{e}")
            return None
    
    def verificar_conexion(self):
        try:
            conn = pyodbc.connect(self.conexion_string)
            if conn:
                conn.close()
                return True
        except Exception as e:
            print(f"Error de conexión: {e}")
            return False
        return False
    
    # ========== MÉTODOS PARA OBTENER DATOS DE COMBOS ==========
    def obtener_estudiantes_combo(self):
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT ID, CONCAT(Carne, ' - ', Nombre) AS Estudiante 
                    FROM Estudiantes 
                    WHERE Estado != 'Eliminado' OR Estado IS NULL
                    ORDER BY Nombre
                """)
                resultados = cursor.fetchall()
                cursor.close()
                conn.close()
                return resultados
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            print(f"Error al obtener estudiantes: {e}")
        return []
    
    def obtener_cursos_combo(self):
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT ID, CONCAT(Codigo, ' - ', Nombre) AS Curso 
                    FROM Cursos 
                    WHERE Estado != 'Eliminado' OR Estado IS NULL
                    ORDER BY Nombre
                """)
                resultados = cursor.fetchall()
                cursor.close()
                conn.close()
                return resultados
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            print(f"Error al obtener cursos: {e}")
        return []
    
    def obtener_docentes_combo(self):
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT ID, Nombre 
                    FROM Docentes 
                    WHERE Estado != 'Eliminado' OR Estado IS NULL
                    ORDER BY Nombre
                """)
                resultados = cursor.fetchall()
                cursor.close()
                conn.close()
                return resultados
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            print(f"Error al obtener docentes: {e}")
        return []
    
    def obtener_cursos_programas_combo(self):
        """Obtiene cursos y programas combinados para el ComboBox"""
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                resultados = []
                
                # Obtener Cursos
                cursor.execute("""
                    SELECT ID, CONCAT('Curso: ', Codigo, ' - ', Nombre) AS Nombre, 'CURSO' AS Tipo
                    FROM Cursos 
                    WHERE Estado != 'Eliminado' OR Estado IS NULL
                    ORDER BY Nombre
                """)
                cursos = cursor.fetchall()
                for curso in cursos:
                    resultados.append((curso[0], curso[1], curso[2]))
                
                # Obtener Programas
                cursor.execute("""
                    SELECT ID, CONCAT('Programa: ', Codigo, ' - ', Nombre) AS Nombre, 'PROGRAMA' AS Tipo
                    FROM Programas 
                    WHERE Estado != 'Eliminado' OR Estado IS NULL
                    ORDER BY Nombre
                """)
                programas = cursor.fetchall()
                for programa in programas:
                    resultados.append((programa[0], programa[1], programa[2]))
                
                cursor.close()
                conn.close()
                return resultados
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            print(f"Error al obtener cursos/programas: {e}")
        return []

    # ========== MÉTODOS CRUD ==========
    def obtener_matriculas(self):
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT m.ID, 
                           CONCAT(e.Carne, ' - ', e.Nombre) AS Estudiante,
                           CASE 
                               WHEN c.Nombre IS NOT NULL THEN CONCAT(c.Codigo, ' - ', c.Nombre)
                               WHEN p.Nombre IS NOT NULL THEN CONCAT(p.Codigo, ' - ', p.Nombre)
                               ELSE 'Desconocido'
                           END AS Curso,
                           d.Nombre AS Docente,
                           m.Fecha_Matricula,
                           m.Estado
                    FROM Matriculas m
                    INNER JOIN Estudiantes e ON m.ID_Estudiante = e.ID
                    LEFT JOIN Cursos c ON m.ID_Curso = c.ID AND m.Tipo_Curso_Programa = 'CURSO'
                    LEFT JOIN Programas p ON m.ID_Curso = p.ID AND m.Tipo_Curso_Programa = 'PROGRAMA'
                    LEFT JOIN Docentes d ON m.ID_Docente = d.ID
                    WHERE m.Estado != 'Eliminado' OR m.Estado IS NULL
                    ORDER BY m.ID DESC
                """)
                resultados = cursor.fetchall()
                cursor.close()
                conn.close()
                return resultados
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            print(f"Error al obtener matrículas: {e}")
        return []
    
    def obtener_matriculas_por_curso(self, id_curso):
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT m.ID, 
                           CONCAT(e.Carne, ' - ', e.Nombre) AS Estudiante,
                           CASE 
                               WHEN c.Nombre IS NOT NULL THEN CONCAT(c.Codigo, ' - ', c.Nombre)
                               WHEN p.Nombre IS NOT NULL THEN CONCAT(p.Codigo, ' - ', p.Nombre)
                               ELSE 'Desconocido'
                           END AS Curso,
                           d.Nombre AS Docente,
                           m.Fecha_Matricula,
                           m.Estado,
                           e.Correo,
                           e.Telefono
                    FROM Matriculas m
                    INNER JOIN Estudiantes e ON m.ID_Estudiante = e.ID
                    LEFT JOIN Cursos c ON m.ID_Curso = c.ID AND m.Tipo_Curso_Programa = 'CURSO'
                    LEFT JOIN Programas p ON m.ID_Curso = p.ID AND m.Tipo_Curso_Programa = 'PROGRAMA'
                    LEFT JOIN Docentes d ON m.ID_Docente = d.ID
                    WHERE m.ID_Curso = ? AND (m.Estado != 'Eliminado' OR m.Estado IS NULL)
                    ORDER BY e.Nombre
                """, (id_curso,))
                resultados = cursor.fetchall()
                cursor.close()
                conn.close()
                return resultados
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            print(f"Error al obtener matrículas por curso: {e}")
        return []
    
    def obtener_matriculas_por_programa(self, id_programa):
        """Obtiene las matrículas de un programa específico"""
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT m.ID, 
                           CONCAT(e.Carne, ' - ', e.Nombre) AS Estudiante,
                           CASE 
                               WHEN c.Nombre IS NOT NULL THEN CONCAT(c.Codigo, ' - ', c.Nombre)
                               WHEN p.Nombre IS NOT NULL THEN CONCAT(p.Codigo, ' - ', p.Nombre)
                               ELSE 'Desconocido'
                           END AS Programa,
                           d.Nombre AS Docente,
                           m.Fecha_Matricula,
                           m.Estado,
                           e.Correo,
                           e.Telefono
                    FROM Matriculas m
                    INNER JOIN Estudiantes e ON m.ID_Estudiante = e.ID
                    LEFT JOIN Cursos c ON m.ID_Curso = c.ID AND m.Tipo_Curso_Programa = 'CURSO'
                    LEFT JOIN Programas p ON m.ID_Curso = p.ID AND m.Tipo_Curso_Programa = 'PROGRAMA'
                    LEFT JOIN Docentes d ON m.ID_Docente = d.ID
                    WHERE m.ID_Curso = ? AND (m.Estado != 'Eliminado' OR m.Estado IS NULL)
                    ORDER BY e.Nombre
                """, (id_programa,))
                resultados = cursor.fetchall()
                cursor.close()
                conn.close()
                return resultados
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            print(f"Error al obtener matrículas por programa: {e}")
        return []
    
    def verificar_matricula_existe(self, id_estudiante, id_curso):
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT COUNT(*) FROM Matriculas 
                    WHERE ID_Estudiante = ? AND ID_Curso = ? 
                    AND (Estado != 'Eliminado' OR Estado IS NULL)
                """, (id_estudiante, id_curso))
                resultado = cursor.fetchone()[0]
                cursor.close()
                conn.close()
                return resultado > 0
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            print(f"Error al verificar: {e}")
        return False
    
    def insertar_matricula(self, id_estudiante, id_curso_programa, tipo_curso_programa, id_docente, fecha, estado):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                query = """
                    SET NOCOUNT ON;
                    INSERT INTO Matriculas (ID_Estudiante, ID_Curso, Tipo_Curso_Programa, ID_Docente, Fecha_Matricula, Estado)
                    VALUES (?, ?, ?, ?, ?, ?)
                """
                cursor.execute(query, (id_estudiante, id_curso_programa, tipo_curso_programa, id_docente, fecha, estado))
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al insertar matrícula: {e}")
            messagebox.showerror("Error al insertar", str(e))
        return False
    
    def actualizar_estado_matricula(self, id, nuevo_estado):
        conn = None
        try:
            # Obtener datos antes
            conn_temp = self.conectar()
            if not conn_temp:
                return False
            
            cursor_temp = conn_temp.cursor()
            cursor_temp.execute("""
                SELECT ID FROM Matriculas WHERE ID = ?
            """, (id,))
            row = cursor_temp.fetchone()
            cursor_temp.close()
            conn_temp.close()
            
            if not row:
                messagebox.showwarning("Advertencia", "La matrícula no existe")
                return False
            
            # Actualizar
            conn = self.conectar()
            if not conn:
                return False
            
            cursor = conn.cursor()
            cursor.execute("UPDATE Matriculas SET Estado = ? WHERE ID = ?", (nuevo_estado, id))
            
            if cursor.rowcount == 0:
                cursor.close()
                conn.rollback()
                conn.close()
                return False
            
            cursor.close()
            
            # Registrar auditoría
            self.registrar_auditoria(conn, "MAT", "UPD", id)
            
            conn.commit()
            conn.close()
            return True
            
        except Exception as e:
            if conn:
                try:
                    conn.rollback()
                except:
                    pass
                try:
                    conn.close()
                except:
                    pass
            print(f"Error al actualizar: {e}")
            messagebox.showerror("Error", f"Error al actualizar:\n{e}")
        return False
    
    def eliminar_matricula_db(self, id_matricula):
        """Borrado lógico + auditoría DEL"""
        conn_temp = None
        conn = None
        try:
            # 1) OBTENER DATOS
            conn_temp = self.conectar()
            if not conn_temp:
                return False
            
            cursor_temp = conn_temp.cursor()
            cursor_temp.execute("SELECT ID FROM Matriculas WHERE ID = ?", (id_matricula,))
            row = cursor_temp.fetchone()
            cursor_temp.close()
            conn_temp.close()
            
            if not row:
                messagebox.showwarning("Advertencia", "La matrícula no existe")
                return False
            
            # 2) ELIMINAR
            conn = self.conectar()
            if not conn:
                return False
            
            cursor = conn.cursor()
            cursor.execute("UPDATE Matriculas SET Estado = 'Eliminado' WHERE ID = ?", (id_matricula,))

            if cursor.rowcount == 0:
                cursor.close()
                conn.rollback()
                conn.close()
                return False

            cursor.close()
            
            # 3) AUDITORÍA
            self.registrar_auditoria(conn, "MAT", "DEL", id_matricula)

            conn.commit()
            conn.close()
            return True

        except Exception as e:
            if conn:
                try:
                    conn.rollback()
                    conn.close()
                except:
                    pass
            if conn_temp:
                try:
                    conn_temp.close()
                except:
                    pass
            print(f"Error al eliminar: {e}")
            messagebox.showerror("Error", f"Error al eliminar:\n{e}")
            return False
    
    # ========== OBTENER IDs ==========
    def obtener_id_estudiante(self, nombre):
        for est in self.estudiantes_data:
            if est[1] == nombre:
                return est[0]
        return None
    
    def obtener_id_curso(self, nombre):
        for curso in self.cursos_data:
            if curso[1] == nombre:
                return curso[0]
        return None
    
    def obtener_id_docente(self, nombre):
        for doc in self.docentes_data:
            if doc[1] == nombre:
                return doc[0]
        return None
    
    def obtener_id_curso_programa(self, nombre):
        """Obtiene el ID del curso o programa seleccionado"""
        for item in self.cursos_programas_data:
            if item[1] == nombre:
                return item[0]
        return None
    
    def obtener_tipo_curso_programa(self, nombre):
        """Obtiene el tipo (CURSO o PROGRAMA) del item seleccionado"""
        for item in self.cursos_programas_data:
            if item[1] == nombre:
                return item[2]
        return None
    
    # ========== INTERFAZ ==========
    def crear_interfaz(self):
        # Frame superior con estado de conexión
        frame_top = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_top.pack(fill="x", padx=10, pady=5)
        
        # Indicador de conexión
        if self.conexion_exitosa:
            self.label_conexion = tk.Label(
                frame_top,
                text="🟢 Conectado a BD",
                font=("Arial", 10),
                bg="#f0f0f0",
                fg="green"
            )
        else:
            self.label_conexion = tk.Label(
                frame_top,
                text="🔴 Sin conexión a BD",
                font=("Arial", 10),
                bg="#f0f0f0",
                fg="red"
            )
        self.label_conexion.pack(side="left")
        
        # Notebook (pestañas)
        self.notebook = ttk.Notebook(self.frame_contenido)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=5)
        
        # Pestañas
        self.tab_matricula = tk.Frame(self.notebook, bg="#f0f0f0")
        self.tab_reportes = tk.Frame(self.notebook, bg="#f0f0f0")
        self.tab_consulta = tk.Frame(self.notebook, bg="#f0f0f0")
        
        self.notebook.add(self.tab_matricula, text="  Matrícula de Estudiantes  ")
        self.notebook.add(self.tab_reportes, text="  Reportes de Estudiantes  ")
        self.notebook.add(self.tab_consulta, text="  Consulta por Curso/Programa  ")
        
        self.crear_tab_matricula()
        self.crear_tab_reportes()
        self.crear_tab_consulta()
    
    def crear_tab_matricula(self):
        # Frame formulario
        frame_form = tk.LabelFrame(self.tab_matricula, text="Nueva Matrícula", font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_form.pack(fill="x", padx=10, pady=10)
        
        # Cargar datos para ComboBox
        self.estudiantes_data = self.obtener_estudiantes_combo()
        self.cursos_programas_data = self.obtener_cursos_programas_combo()
        self.cursos_data = self.obtener_cursos_combo()
        self.docentes_data = self.obtener_docentes_combo()
        
        # Fila 1: Estudiante
        tk.Label(frame_form, text="Estudiante:", bg="#f0f0f0", font=("Arial", 10), width=20, anchor="e").grid(row=0, column=0, padx=10, pady=8)
        estudiantes_nombres = [est[1] for est in self.estudiantes_data]
        self.combo_estudiante = ttk.Combobox(frame_form, textvariable=self.var_estudiante, values=estudiantes_nombres, width=40, font=("Arial", 10), state="readonly")
        self.combo_estudiante.grid(row=0, column=1, padx=10, pady=8, sticky="w")
        
        # Fila 2: Curso/Programa (COMBINADO)
        tk.Label(frame_form, text="Curso/Programa:", bg="#f0f0f0", font=("Arial", 10), width=20, anchor="e").grid(row=1, column=0, padx=10, pady=8)
        cursos_programas_nombres = [item[1] for item in self.cursos_programas_data]
        self.combo_curso_programa = ttk.Combobox(frame_form, textvariable=self.var_curso_programa, values=cursos_programas_nombres, width=40, font=("Arial", 10), state="readonly")
        self.combo_curso_programa.grid(row=1, column=1, padx=10, pady=8, sticky="w")
        
        # Fila 3: Docente
        tk.Label(frame_form, text="Docente:", bg="#f0f0f0", font=("Arial", 10), width=20, anchor="e").grid(row=2, column=0, padx=10, pady=8)
        docentes_nombres = [doc[1] for doc in self.docentes_data]
        self.combo_docente = ttk.Combobox(frame_form, textvariable=self.var_docente, values=docentes_nombres, width=40, font=("Arial", 10), state="readonly")
        self.combo_docente.grid(row=2, column=1, padx=10, pady=8, sticky="w")
        
        # Fila 4: Fecha con botón de calendario
        tk.Label(frame_form, text="Fecha (YYYY-MM-DD):", bg="#f0f0f0", font=("Arial", 10), width=20, anchor="e").grid(row=3, column=0, padx=10, pady=8)
        
        frame_fecha = tk.Frame(frame_form, bg="#f0f0f0")
        frame_fecha.grid(row=3, column=1, padx=10, pady=8, sticky="w")
        
        entry_fecha = tk.Entry(frame_fecha, textvariable=self.var_fecha, width=35, font=("Arial", 10))
        entry_fecha.pack(side="left")
        self.var_fecha.set(str(date.today()))
        
        # Botón para abrir calendario
        btn_calendario = tk.Button(
            frame_fecha,
            text="📅",
            font=("Arial", 12),
            bg="#4a4a6a",
            fg="white",
            cursor="hand2",
            command=self.abrir_calendario
        )
        btn_calendario.pack(side="left", padx=5)
        
        # Fila 5: Estado
        tk.Label(frame_form, text="Estado:", bg="#f0f0f0", font=("Arial", 10), width=20, anchor="e").grid(row=4, column=0, padx=10, pady=8)
        estados = ["Activa", "Inactiva", "Pendiente", "Completada"]
        self.combo_estado = ttk.Combobox(frame_form, textvariable=self.var_estado, values=estados, width=40, font=("Arial", 10), state="readonly")
        self.combo_estado.grid(row=4, column=1, padx=10, pady=8, sticky="w")
        self.combo_estado.set("Activa")
        
        # Frame Botones (centrados)
        frame_botones = tk.Frame(frame_form, bg="#f0f0f0")
        frame_botones.grid(row=5, column=0, columnspan=2, pady=15)
        
        # Centrar el frame de botones
        frame_form.grid_columnconfigure(0, weight=1)
        frame_form.grid_columnconfigure(1, weight=1)
        
        # Botones en el centro
        btn_matricular = tk.Button(frame_botones, text="Matricular", width=12, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.matricular)
        btn_cambiar = tk.Button(frame_botones, text="Cambiar estado", width=18, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.cambiar_estado_popup)
        btn_eliminar = tk.Button(frame_botones, text="Eliminar", width=14, bg="#8b0000", fg="white", font=("Arial", 10), cursor="hand2", command=self.eliminar_seleccion)
        btn_refrescar = tk.Button(frame_botones, text="Refrescar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.refrescar)
        btn_consulta = tk.Button(frame_botones, text="Ir a Consulta", width=14, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.mostrar_consulta_curso)
        
        btn_matricular.grid(row=0, column=0, padx=5)
        btn_cambiar.grid(row=0, column=1, padx=5)
        btn_eliminar.grid(row=0, column=2, padx=5)
        btn_refrescar.grid(row=0, column=3, padx=5)
        btn_consulta.grid(row=0, column=4, padx=5)
        
        # Frame Tabla
        frame_tabla = tk.Frame(self.tab_matricula, bg="#f0f0f0")
        frame_tabla.pack(expand=True, fill="both", padx=10, pady=10)
        
        columnas = ("ID", "Estudiante", "Curso/Programa", "Docente", "Fecha", "Estado")
        self.tree_matriculas = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=12)
        
        anchos = [40, 180, 250, 150, 100, 80]
        for col, ancho in zip(columnas, anchos):
            self.tree_matriculas.heading(col, text=col)
            self.tree_matriculas.column(col, width=ancho, anchor="center")
        
        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree_matriculas.yview)
        scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal", command=self.tree_matriculas.xview)
        self.tree_matriculas.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        # Binding para doble clic
        self.tree_matriculas.bind("<Double-1>", self.abrir_detalles_matricula)
        
        self.tree_matriculas.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)
        
        self.cargar_matriculas()
    
    def abrir_calendario(self):
        """Abre el selector de fecha con calendario"""
        selector = SelectorFecha(
            self.frame_contenido,
            self.var_fecha,
            fecha_minima=date.today()
        )
        selector.abrir_calendario()
    
    def crear_tab_reportes(self):
        tk.Label(
            self.tab_reportes,
            text="Reportes de Estudiantes",
            font=("Arial", 16, "bold"),
            bg="#f0f0f0"
        ).pack(pady=20)
        
        frame_botones = tk.Frame(self.tab_reportes, bg="#f0f0f0")
        frame_botones.pack(pady=20)
        
        tk.Button(frame_botones, text="Estudiantes Matriculados", width=25, bg="#4a4a6a", fg="white", font=("Arial", 11), cursor="hand2", command=self.reporte_matriculados).grid(row=0, column=0, padx=10, pady=10)
        tk.Button(frame_botones, text="Estudiantes por Curso", width=25, bg="#4a4a6a", fg="white", font=("Arial", 11), cursor="hand2", command=self.reporte_por_curso).grid(row=0, column=1, padx=10, pady=10)
        tk.Button(frame_botones, text="Matrículas Pendientes", width=25, bg="#4a4a6a", fg="white", font=("Arial", 11), cursor="hand2", command=self.reporte_pendientes).grid(row=1, column=0, padx=10, pady=10)
        tk.Button(frame_botones, text="Exportar a Excel", width=25, bg="#2e7d32", fg="white", font=("Arial", 11), cursor="hand2", command=self.exportar_excel).grid(row=1, column=1, padx=10, pady=10)
        
        self.frame_reporte = tk.Frame(self.tab_reportes, bg="#f0f0f0")
        self.frame_reporte.pack(expand=True, fill="both", padx=10, pady=10)
    
    def crear_tab_consulta(self):
        frame_filtro = tk.Frame(self.tab_consulta, bg="#f0f0f0")
        frame_filtro.pack(fill="x", padx=10, pady=10)
        
        tk.Label(frame_filtro, text="Seleccione Curso/Programa:", bg="#f0f0f0", font=("Arial", 11)).pack(side="left", padx=10)
        
        # Usar cursos y programas combinados
        cursos_programas_nombres = [item[1] for item in self.cursos_programas_data]
        self.combo_consulta_curso = ttk.Combobox(frame_filtro, values=cursos_programas_nombres, width=40, font=("Arial", 10), state="readonly")
        self.combo_consulta_curso.pack(side="left", padx=10)
        
        tk.Button(frame_filtro, text="Buscar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.buscar_por_curso).pack(side="left", padx=10)
        tk.Button(frame_filtro, text="Mostrar Todos", width=12, bg="#2e7d32", fg="white", font=("Arial", 10), cursor="hand2", command=self.mostrar_todos_cursos).pack(side="left", padx=10)
        tk.Button(frame_filtro, text="Limpiar", width=10, bg="#ff8c00", fg="white", font=("Arial", 10), cursor="hand2", command=self.limpiar_consulta).pack(side="left", padx=10)
        
        frame_tabla = tk.Frame(self.tab_consulta, bg="#f0f0f0")
        frame_tabla.pack(expand=True, fill="both", padx=10, pady=10)
        
        columnas = ("ID", "Estudiante", "Curso/Programa", "Docente", "Fecha", "Estado", "Correo", "Teléfono")
        self.tree_consulta = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=15)
        
        anchos = [40, 180, 200, 120, 100, 80, 180, 100]
        for col, ancho in zip(columnas, anchos):
            self.tree_consulta.heading(col, text=col)
            self.tree_consulta.column(col, width=ancho, anchor="center")
        
        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree_consulta.yview)
        scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal", command=self.tree_consulta.xview)
        self.tree_consulta.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        self.tree_consulta.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)

    def mostrar_todos_cursos(self):
        """Muestra todas las matrículas"""
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT m.ID, 
                           CONCAT(e.Carne, ' - ', e.Nombre) AS Estudiante,
                           CASE 
                               WHEN c.Nombre IS NOT NULL THEN CONCAT(c.Codigo, ' - ', c.Nombre)
                               WHEN p.Nombre IS NOT NULL THEN CONCAT(p.Codigo, ' - ', p.Nombre)
                               ELSE 'Desconocido'
                           END AS Curso,
                           d.Nombre AS Docente,
                           m.Fecha_Matricula,
                           m.Estado,
                           e.Correo,
                           e.Telefono
                    FROM Matriculas m
                    INNER JOIN Estudiantes e ON m.ID_Estudiante = e.ID
                    LEFT JOIN Cursos c ON m.ID_Curso = c.ID AND m.Tipo_Curso_Programa = 'CURSO'
                    LEFT JOIN Programas p ON m.ID_Curso = p.ID AND m.Tipo_Curso_Programa = 'PROGRAMA'
                    LEFT JOIN Docentes d ON m.ID_Docente = d.ID
                    WHERE m.Estado != 'Eliminado' OR m.Estado IS NULL
                    ORDER BY e.Nombre
                """)
                matriculas = cursor.fetchall()
                cursor.close()
                conn.close()
                
                # Limpiar tabla
                for item in self.tree_consulta.get_children():
                    self.tree_consulta.delete(item)
                
                # Insertar datos
                for mat in matriculas:
                    valores = (mat[0], mat[1] or "", mat[2] or "", mat[3] or "", mat[4] or "", mat[5] or "Activa", mat[6] or "", mat[7] or "")
                    self.tree_consulta.insert("", "end", values=valores)
                
                self.combo_consulta_curso.set("")
                messagebox.showinfo("Info", f"Se encontraron {len(matriculas)} matrículas")
                    
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            messagebox.showerror("Error", f"Error: {e}")

    def limpiar_consulta(self):
        """Limpia la tabla y el combo de consulta"""
        for item in self.tree_consulta.get_children():
            self.tree_consulta.delete(item)
        self.combo_consulta_curso.set("")

    # ========== FUNCIONES DE ACCIONES ==========
    def cargar_matriculas(self):
        for item in self.tree_matriculas.get_children():
            self.tree_matriculas.delete(item)
        matriculas = self.obtener_matriculas()
        for mat in matriculas:
            valores = (mat[0], mat[1] or "", mat[2] or "", mat[3] or "", mat[4] or "", mat[5] or "Activa")
            self.tree_matriculas.insert("", "end", values=valores)
    
    def matricular(self):
        if not self.var_estudiante.get() or not self.var_curso_programa.get():
            messagebox.showwarning("Advertencia", "Estudiante y Curso/Programa son obligatorios")
            return
        
        id_est = self.obtener_id_estudiante(self.var_estudiante.get())
        id_curso_programa = self.obtener_id_curso_programa(self.var_curso_programa.get())
        id_docente = self.obtener_id_docente(self.var_docente.get()) if self.var_docente.get() else None
        tipo = self.obtener_tipo_curso_programa(self.var_curso_programa.get())
        
        # Validación completa
        es_valido, errores, advertencias = self.validador.validar_matricula_completa(
            id_est, id_curso_programa, id_docente, 
            self.var_fecha.get(), tipo
        )
        
        if not es_valido:
            messagebox.showerror("Errores de validación", "\n".join(errores))
            return
        
        # Mostrar advertencias si las hay
        if advertencias:
            continuar = messagebox.askyesno(
                "Advertencias", 
                "Se encontraron las siguientes advertencias:\n\n" + 
                "\n".join(advertencias) + 
                "\n\n¿Desea continuar?"
            )
            if not continuar:
                return
        
        # Insertar matrícula
        resultado = self.insertar_matricula(
            id_est, id_curso_programa, tipo, id_docente,
            self.var_fecha.get(), self.var_estado.get()
        )
        
        if resultado:
            messagebox.showinfo("Éxito", "Matrícula realizada correctamente")
            self.limpiar_formulario()
            self.cargar_matriculas()
    
    def cambiar_estado_popup(self):
        seleccion = self.tree_matriculas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una matrícula")
            return
        
        item = self.tree_matriculas.item(seleccion[0])
        id_matricula = item["values"][0]
        estado_actual = item["values"][5]
        
        popup = tk.Toplevel()
        popup.title("Cambiar Estado")
        popup.geometry("300x150")
        popup.resizable(False, False)
        popup.transient()
        popup.grab_set()
        
        tk.Label(popup, text=f"Estado actual: {estado_actual}", font=("Arial", 11)).pack(pady=10)
        tk.Label(popup, text="Nuevo estado:", font=("Arial", 10)).pack()
        
        var_nuevo_estado = tk.StringVar()
        estados = ["Activa", "Inactiva", "Pendiente", "Completada"]
        combo = ttk.Combobox(popup, textvariable=var_nuevo_estado, values=estados, state="readonly", width=20)
        combo.pack(pady=10)
        combo.set(estado_actual)
        
        def guardar_estado():
            if self.actualizar_estado_matricula(id_matricula, var_nuevo_estado.get()):
                messagebox.showinfo("Éxito", "Estado actualizado")
                popup.destroy()
                self.cargar_matriculas()
        
        tk.Button(popup, text="Guardar", bg="#4a4a6a", fg="white", command=guardar_estado).pack(pady=10)
    
    def eliminar_seleccion(self):
        seleccion = self.tree_matriculas.selection()
        if not seleccion:
            messagebox.showwarning("Advertencia", "Seleccione una matrícula para eliminar")
            return
        
        confirmacion = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar esta matrícula?")
        if confirmacion:
            item = self.tree_matriculas.item(seleccion[0])
            id_matricula = item["values"][0]
            if self.eliminar_matricula_db(id_matricula):
                messagebox.showinfo("Éxito", "Matrícula eliminada correctamente")
                self.cargar_matriculas()
    
    def abrir_detalles_matricula(self, event):
        """Abre ventana con detalles de la matrícula al hacer doble clic"""
        seleccion = self.tree_matriculas.selection()
        if not seleccion:
            return
        
        item = self.tree_matriculas.item(seleccion[0])
        valores = item["values"]
        
        id_matricula = valores[0]
        estudiante = valores[1]
        curso = valores[2]
        docente = valores[3]
        fecha = valores[4]
        estado = valores[5]
        
        # Crear ventana de detalles
        detalle_window = tk.Toplevel(self.frame_contenido)
        detalle_window.title(f"Detalles Matrícula ID: {id_matricula}")
        detalle_window.geometry("500x350")
        detalle_window.resizable(False, False)
        detalle_window.transient(self.frame_contenido)
        detalle_window.grab_set()
        
        # Centrar ventana
        detalle_window.update_idletasks()
        x = (detalle_window.winfo_screenwidth() - 500) // 2
        y = (detalle_window.winfo_screenheight() - 350) // 2
        detalle_window.geometry(f"500x350+{x}+{y}")
        
        # Frame título
        frame_titulo = tk.Frame(detalle_window, bg="#4a4a6a")
        frame_titulo.pack(fill="x", padx=0, pady=0)
        
        tk.Label(
            frame_titulo,
            text=f"Matrícula ID: {id_matricula}",
            font=("Arial", 14, "bold"),
            bg="#4a4a6a",
            fg="white"
        ).pack(pady=10)
        
        # Frame datos
        frame_datos = tk.LabelFrame(detalle_window, text="Información de la Matrícula", font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_datos.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Mostrar datos en la ventana
        datos_dict = {
            "ID Matrícula": id_matricula,
            "Estudiante": estudiante,
            "Curso/Programa": curso,
            "Docente": docente,
            "Fecha Matrícula": fecha,
            "Estado Actual": estado
        }
        
        row = 0
        for etiqueta, valor in datos_dict.items():
            tk.Label(frame_datos, text=f"{etiqueta}:", font=("Arial", 10, "bold"), bg="#f0f0f0", anchor="w").grid(row=row, column=0, sticky="w", padx=10, pady=8)
            tk.Label(frame_datos, text=str(valor), font=("Arial", 10), bg="#f0f0f0", fg="#333333", anchor="w").grid(row=row, column=1, sticky="w", padx=10, pady=8)
            row += 1
        
        frame_datos.grid_columnconfigure(0, weight=1)
        frame_datos.grid_columnconfigure(1, weight=1)
        
        # Frame cambiar estado
        frame_estado = tk.LabelFrame(detalle_window, text="Cambiar Estado", font=("Arial", 10, "bold"), bg="#f0f0f0")
        frame_estado.pack(fill="x", padx=15, pady=10)
        
        tk.Label(frame_estado, text="Nuevo Estado:", font=("Arial", 9), bg="#f0f0f0").pack(side="left", padx=10, pady=8)
        
        var_nuevo_estado = tk.StringVar(value=estado)
        estados = ["Activa", "Inactiva", "Pendiente", "Completada"]
        combo_estado = ttk.Combobox(frame_estado, textvariable=var_nuevo_estado, values=estados, state="readonly", width=25, font=("Arial", 9))
        combo_estado.pack(side="left", padx=10, pady=8)
        
        # Frame botones
        frame_botones = tk.Frame(detalle_window, bg="#f0f0f0")
        frame_botones.pack(fill="x", padx=15, pady=15)
        
        def guardar_cambios():
            nuevo_estado = var_nuevo_estado.get()
            if nuevo_estado != estado:
                if self.actualizar_estado_matricula(id_matricula, nuevo_estado):
                    messagebox.showinfo("Éxito", f"Matrícula actualizada a: {nuevo_estado}")
                    detalle_window.destroy()
                    self.cargar_matriculas()
                else:
                    messagebox.showerror("Error", "Error al actualizar la matrícula")
            else:
                messagebox.showinfo("Info", "No hay cambios que guardar")
        
        def cerrar():
            detalle_window.destroy()
        
        tk.Button(frame_botones, text="Guardar Cambios", width=16, bg="#2e7d32", fg="white", font=("Arial", 10, "bold"), cursor="hand2", command=guardar_cambios).pack(side="left", padx=5)
        tk.Button(frame_botones, text="Cerrar", width=16, bg="#666666", fg="white", font=("Arial", 10), cursor="hand2", command=cerrar).pack(side="left", padx=5)
    
    def refrescar(self):
        self.estudiantes_data = self.obtener_estudiantes_combo()
        self.cursos_programas_data = self.obtener_cursos_programas_combo()
        self.cursos_data = self.obtener_cursos_combo()
        self.docentes_data = self.obtener_docentes_combo()
        
        self.combo_estudiante['values'] = [est[1] for est in self.estudiantes_data]
        self.combo_curso_programa['values'] = [item[1] for item in self.cursos_programas_data]
        self.combo_docente['values'] = [doc[1] for doc in self.docentes_data]
        self.combo_consulta_curso['values'] = [item[1] for item in self.cursos_programas_data]
        
        self.cargar_matriculas()
        messagebox.showinfo("Info", "Datos actualizados")
    
    def limpiar_formulario(self):
        self.var_estudiante.set("")
        self.var_curso_programa.set("")
        self.var_docente.set("")
        self.var_fecha.set(str(date.today()))
        self.var_estado.set("Activa")
    
    def mostrar_consulta_curso(self):
        self.notebook.select(self.tab_consulta)
    
    def buscar_por_curso(self):
        if not self.combo_consulta_curso.get():
            messagebox.showwarning("Advertencia", "Seleccione un curso/programa")
            return
        
        seleccion = self.combo_consulta_curso.get()
        id_seleccion = self.obtener_id_curso_programa(seleccion)
        tipo = self.obtener_tipo_curso_programa(seleccion)
        
        for item in self.tree_consulta.get_children():
            self.tree_consulta.delete(item)
        
        if tipo == "CURSO":
            matriculas = self.obtener_matriculas_por_curso(id_seleccion)
        else:
            matriculas = self.obtener_matriculas_por_programa(id_seleccion)
        
        for mat in matriculas:
            valores = (mat[0], mat[1] or "", mat[2] or "", mat[3] or "", mat[4] or "", mat[5] or "Activa", mat[6] or "", mat[7] or "")
            self.tree_consulta.insert("", "end", values=valores)
        
        if not matriculas:
            messagebox.showinfo("Info", "No se encontraron matrículas para esto")
    
    # ========== REPORTES ==========
    def reporte_matriculados(self):
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT COUNT(*) AS Total,
                           SUM(CASE WHEN m.Estado = 'Activa' THEN 1 ELSE 0 END) AS Activas,
                           SUM(CASE WHEN m.Estado = 'Pendiente' THEN 1 ELSE 0 END) AS Pendientes,
                           SUM(CASE WHEN m.Estado = 'Completada' THEN 1 ELSE 0 END) AS Completadas,
                           SUM(CASE WHEN m.Estado = 'Inactiva' THEN 1 ELSE 0 END) AS Inactivas
                    FROM Matriculas m
                    WHERE m.Estado != 'Eliminado' OR m.Estado IS NULL
                """)
                resultado = cursor.fetchone()
                cursor.close()
                conn.close()
                
                messagebox.showinfo(
                    "Reporte de Matrículas",
                    f"RESUMEN DE MATRÍCULAS\n\n"
                    f"Total: {resultado[0]}\n"
                    f"Activas: {resultado[1]}\n"
                    f"Pendientes: {resultado[2]}\n"
                    f"Completadas: {resultado[3]}\n"
                    f"Inactivas: {resultado[4]}"
                )
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            messagebox.showerror("Error", f"Error: {e}")
    
    def reporte_por_curso(self):
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT Nombre, Cantidad
                    FROM (
                        -- Cursos
                        SELECT c.Nombre, COUNT(m.ID) AS Cantidad
                        FROM Cursos c
                        LEFT JOIN Matriculas m ON c.ID = m.ID_Curso 
                            AND m.Tipo_Curso_Programa = 'CURSO'
                            AND (m.Estado != 'Eliminado' OR m.Estado IS NULL)
                        WHERE c.Estado != 'Eliminado' OR c.Estado IS NULL
                        GROUP BY c.Nombre
                        
                        UNION ALL
                        
                        -- Programas
                        SELECT p.Nombre, COUNT(m.ID) AS Cantidad
                        FROM Programas p
                        LEFT JOIN Matriculas m ON p.ID = m.ID_Curso 
                            AND m.Tipo_Curso_Programa = 'PROGRAMA'
                            AND (m.Estado != 'Eliminado' OR m.Estado IS NULL)
                        WHERE p.Estado != 'Eliminado' OR p.Estado IS NULL
                        GROUP BY p.Nombre
                    ) AS CursosProgramas
                    ORDER BY Cantidad DESC
                """)
                resultados = cursor.fetchall()
                cursor.close()
                conn.close()
                
                reporte = "ESTUDIANTES POR CURSO/PROGRAMA\n\n"
                total = 0
                for item in resultados:
                    reporte += f"{item[0]}: {item[1] or 0}\n"
                    total += item[1] or 0
                reporte += f"\nTOTAL: {total}"
                
                messagebox.showinfo("Reporte", reporte)
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            messagebox.showerror("Error", f"Error: {e}")
    
    def reporte_pendientes(self):
        conn = None
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT e.Nombre, 
                           CASE 
                               WHEN c.Nombre IS NOT NULL THEN CONCAT(c.Codigo, ' - ', c.Nombre)
                               WHEN p.Nombre IS NOT NULL THEN CONCAT(p.Codigo, ' - ', p.Nombre)
                               ELSE 'Desconocido'
                           END AS Curso,
                           m.Fecha_Matricula
                    FROM Matriculas m
                    INNER JOIN Estudiantes e ON m.ID_Estudiante = e.ID
                    LEFT JOIN Cursos c ON m.ID_Curso = c.ID AND m.Tipo_Curso_Programa = 'CURSO'
                    LEFT JOIN Programas p ON m.ID_Curso = p.ID AND m.Tipo_Curso_Programa = 'PROGRAMA'
                    WHERE m.Estado = 'Pendiente' AND (m.Estado != 'Eliminado' OR m.Estado IS NULL)
                    ORDER BY m.Fecha_Matricula
                """)
                resultados = cursor.fetchall()
                cursor.close()
                conn.close()
                
                if resultados:
                    reporte = f"MATRÍCULAS PENDIENTES ({len(resultados)})\n\n"
                    for mat in resultados:
                        reporte += f"{mat[0]}\n{mat[1]}\n{mat[2]}\n\n"
                else:
                    reporte = "No hay pendientes"
                
                messagebox.showinfo("Pendientes", reporte)
        except Exception as e:
            if conn:
                try:
                    conn.close()
                except:
                    pass
            messagebox.showerror("Error", f"Error: {e}")
    
    def exportar_excel(self):
        try:
            matriculas = self.obtener_matriculas()
            
            if not matriculas:
                messagebox.showwarning("Advertencia", "No hay datos para exportar")
                return
            
            archivo = filedialog.asksaveasfilename(
                title="Guardar archivo",
                defaultextension=".csv",
                filetypes=[("CSV", "*.csv"), ("Excel", "*.xlsx")],
                initialfile=f"Matriculas_{date.today().strftime('%Y%m%d')}"
            )
            
            if not archivo:
                return
            
            if archivo.endswith('.xlsx'):
                self.exportar_xlsx(archivo, matriculas)
            else:
                self.exportar_csv(archivo, matriculas)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error: {e}")
    
    def exportar_csv(self, archivo, matriculas):
        try:
            with open(archivo, 'w', encoding='utf-8-sig') as f:
                f.write("ID;Estudiante;Curso;Docente;Fecha;Estado\n")
                
                for mat in matriculas:
                    linea = f"{mat[0]};{mat[1] or ''};{mat[2] or ''};{mat[3] or ''};{mat[4] or ''};{mat[5] or 'Activa'}\n"
                    f.write(linea)
            
            messagebox.showinfo("Éxito", f"Archivo guardado:\n{archivo}\n\nTotal: {len(matriculas)} registros")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error CSV: {e}")
    
    def exportar_xlsx(self, archivo, matriculas):
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
            
            wb = Workbook()
            ws = wb.active
            ws.title = "Matrículas"
            
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="4a4a6a", end_color="4a4a6a", fill_type="solid")
            border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
            
            encabezados = ["ID", "Estudiante", "Curso", "Docente", "Fecha", "Estado"]
            for col, encabezado in enumerate(encabezados, 1):
                celda = ws.cell(row=1, column=col, value=encabezado)
                celda.font = header_font
                celda.fill = header_fill
                celda.border = border
            
            for fila, mat in enumerate(matriculas, 2):
                ws.cell(row=fila, column=1, value=mat[0]).border = border
                ws.cell(row=fila, column=2, value=mat[1] or "").border = border
                ws.cell(row=fila, column=3, value=mat[2] or "").border = border
                ws.cell(row=fila, column=4, value=mat[3] or "").border = border
                ws.cell(row=fila, column=5, value=mat[4] or "").border = border
                ws.cell(row=fila, column=6, value=mat[5] or "Activa").border = border
            
            wb.save(archivo)
            messagebox.showinfo("Éxito", f"Archivo guardado:\n{archivo}\n\nTotal: {len(matriculas)} registros")
                
        except ImportError:
            messagebox.showerror("Error", "Se requiere openpyxl. Usando CSV en su lugar.")
            archivo_csv = archivo.replace('.xlsx', '.csv')
            self.exportar_csv(archivo_csv, matriculas)
        except Exception as e:
            messagebox.showerror("Error", f"Error XLSX: {e}")