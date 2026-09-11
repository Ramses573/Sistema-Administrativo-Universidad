import tkinter as tk
from tkinter import ttk, messagebox
import pyodbc
from datetime import date

class AsignacionDocentes:
    def __init__(self, frame_contenido, conexion_string, usuario="Sistema"):
        self.frame_contenido = frame_contenido
        self.conexion_string = conexion_string
        self.usuario = usuario

        # Variables para el formulario
        self.var_id = tk.StringVar()
        self.var_curso = tk.StringVar()
        self.var_docente = tk.StringVar()
        self.var_periodo = tk.StringVar()
        self.var_fecha_inicio = tk.StringVar()
        self.var_fecha_fin = tk.StringVar()
        self.var_estado = tk.StringVar(value="Activa") # Modificado el valor por defecto
        
        # Datos para combobox
        self.cursos_data = []
        self.docentes_data = []
        self.periodos_data = {}  # Diccionario: {nombre_periodo: (fecha_inicio, fecha_fin)}
        
        self.crear_interfaz()
        self.cargar_combos()
        self.detectar_periodo_automatico()  # Detectar período actual al iniciar
        self.cargar_asignaciones()

    # ========== CONEXIÓN ==========
    def conectar(self):
        try:
            conn = pyodbc.connect(self.conexion_string)
            return conn
        except Exception as e:
            messagebox.showerror("Error de conexión", f"No se pudo conectar:\n{e}")
            return None

    # ========== INTERFAZ GRÁFICA ==========
    def crear_interfaz(self):
        # Frame del formulario
        frame_form = tk.LabelFrame(self.frame_contenido, text="Asignar Docente a Curso", font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_form.pack(fill="x", padx=10, pady=10)

        # Campos
        tk.Label(frame_form, text="Curso/Programa:", bg="#f0f0f0", font=("Arial", 10), width=25, anchor="w").grid(row=0, column=0, padx=10, pady=5)
        self.combo_curso = ttk.Combobox(frame_form, textvariable=self.var_curso, width=40, state="readonly")
        self.combo_curso.grid(row=0, column=1, padx=10, pady=5, sticky="w")
        self.combo_curso.bind("<<ComboboxSelected>>", self.filtrar_docentes_por_curso)

        tk.Label(frame_form, text="Docente:", bg="#f0f0f0", font=("Arial", 10), width=25, anchor="w").grid(row=1, column=0, padx=10, pady=5)
        self.combo_docente = ttk.Combobox(frame_form, textvariable=self.var_docente, width=40, state="readonly")
        self.combo_docente.grid(row=1, column=1, padx=10, pady=5, sticky="w")

        # --- PERÍODO (Solo lectura - se determina automáticamente) ---
        tk.Label(frame_form, text="Período:", bg="#f0f0f0", font=("Arial", 10), width=25, anchor="w").grid(row=2, column=0, padx=10, pady=5)
        self.combo_periodo = ttk.Entry(frame_form, textvariable=self.var_periodo, width=19, state="readonly")
        self.combo_periodo.grid(row=2, column=1, padx=10, pady=5, sticky="w")

        # --- FECHAS (Solo lectura) ---
        tk.Label(frame_form, text="Fecha Inicio (YYYY-MM-DD):", bg="#f0f0f0", font=("Arial", 10), width=25, anchor="w").grid(row=3, column=0, padx=10, pady=5)
        self.entry_inicio = ttk.Entry(frame_form, textvariable=self.var_fecha_inicio, width=20, state="readonly")
        self.entry_inicio.grid(row=3, column=1, padx=10, pady=5, sticky="w")

        tk.Label(frame_form, text="Fecha Fin (YYYY-MM-DD):", bg="#f0f0f0", font=("Arial", 10), width=25, anchor="w").grid(row=4, column=0, padx=10, pady=5)
        self.entry_fin = ttk.Entry(frame_form, textvariable=self.var_fecha_fin, width=20, state="readonly")
        self.entry_fin.grid(row=4, column=1, padx=10, pady=5, sticky="w")

        tk.Label(frame_form, text="Estado:", bg="#f0f0f0", font=("Arial", 10), width=25, anchor="w").grid(row=5, column=0, padx=10, pady=5)
        # Modificadas las opciones del combobox
        self.combo_estado = ttk.Combobox(frame_form, textvariable=self.var_estado, values=["Activa", "Inactiva", "Suspendida", "Vacaciones", "Otra"], width=17, state="readonly")
        self.combo_estado.grid(row=5, column=1, padx=10, pady=5, sticky="w")

        # Botones
        frame_botones = tk.Frame(frame_form, bg="#f0f0f0")
        frame_botones.grid(row=6, column=0, columnspan=2, pady=15)
        
        frame_form.grid_columnconfigure(0, weight=1)
        frame_form.grid_columnconfigure(1, weight=1)

        # Mismos colores, textos actualizados basados en la imagen
        tk.Button(frame_botones, text="Nuevo", width=12, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.limpiar_formulario).grid(row=0, column=0, padx=5)
        tk.Button(frame_botones, text="Guardar", width=12, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.guardar).grid(row=0, column=1, padx=5)
        tk.Button(frame_botones, text="Actualizar", width=12, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.actualizar).grid(row=0, column=2, padx=5)
        tk.Button(frame_botones, text="Eliminar", width=12, bg="#8b0000", fg="white", font=("Arial", 10), cursor="hand2", command=self.eliminar).grid(row=0, column=3, padx=5)
        tk.Button(frame_botones, text="Refrescar", width=12, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.refrescar).grid(row=0, column=4, padx=5)

        # Frame de Tabla 
        frame_tabla = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_tabla.pack(expand=True, fill="both", padx=10, pady=5)

        columnas = ("ID", "Curso/Programa", "Docente", "Período", "Inicio", "Fin", "Estado")
        self.tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=10)

        anchos = [40, 200, 200, 80, 80, 80, 80]
        for col, ancho in zip(columnas, anchos):
            self.tree.heading(col, text=col)
            # Ahora todo está centrado por defecto
            self.tree.column(col, width=ancho, anchor="center")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree.yview)
        scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)

        self.tree.bind("<<TreeviewSelect>>", self.seleccionar_registro)

    # ========== MÉTODOS FETCH ==========
    def cargar_combos(self):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                self.cursos_data = []
                
                cursor.execute("SELECT ID, CONCAT('Curso: ', Codigo, ' - ', Nombre) FROM Cursos WHERE (Estado != 'Eliminado' OR Estado IS NULL) AND Nombre IS NOT NULL AND Nombre != ''")
                for c in cursor.fetchall():
                    self.cursos_data.append((c[0], c[1], "CURSO")) 
                    
                cursor.execute("SELECT ID, CONCAT('Programa: ', Codigo, ' - ', Nombre) FROM Programas WHERE (Estado != 'Eliminado' OR Estado IS NULL) AND Nombre IS NOT NULL AND Nombre != ''")
                for p in cursor.fetchall():
                    self.cursos_data.append((p[0], p[1], "PROGRAMA"))

                self.combo_curso['values'] = [c[1] for c in self.cursos_data]
                
                # Cargar períodos desde tabla maestra
                self.cargar_periodos()
                
                conn.close()
        except Exception as e:
            print(f"Error cargando combos: {e}")

    def cargar_periodos(self):
        """Carga los períodos desde la tabla maestra Periodo"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                # Consultar tabla Periodo
                cursor.execute("""
                    SELECT Nombre, Fecha_Inicio, Fecha_Fin
                    FROM Periodo
                    WHERE Estado IS NULL OR Estado != 'Eliminado'
                    ORDER BY Fecha_Inicio
                """)
                
                periodo_lista = cursor.fetchall()
                self.periodos_data = {}
                
                # Almacenar en diccionario: {nombre: (fecha_inicio, fecha_fin)}
                for periodo in periodo_lista:
                    nombre = periodo[0]  # ej: '2026-I'
                    fecha_ini = periodo[1]  # datetime.date
                    fecha_fin = periodo[2]  # datetime.date
                    
                    # Convertir a string YYYY-MM-DD si es necesario
                    if fecha_ini:
                        fecha_ini_str = fecha_ini.strftime("%Y-%m-%d") if hasattr(fecha_ini, 'strftime') else str(fecha_ini)
                    else:
                        fecha_ini_str = ""
                    
                    if fecha_fin:
                        fecha_fin_str = fecha_fin.strftime("%Y-%m-%d") if hasattr(fecha_fin, 'strftime') else str(fecha_fin)
                    else:
                        fecha_fin_str = ""
                    
                    self.periodos_data[nombre] = (fecha_ini_str, fecha_fin_str)
                
                conn.close()
                
                # Detectar automáticamente el período actual
                self.detectar_periodo_automatico()
                
        except Exception as e:
            print(f"Error cargando períodos: {e}")
            # Si falla, usar valores por defecto
            self.periodos_data = {
                "2026-I": ("2026-01-01", "2026-04-30"),
                "2026-II": ("2026-05-01", "2026-08-10"),
                "2026-III": ("2026-08-20", "2026-12-20")
            }
            self.detectar_periodo_automatico()

    def detectar_periodo_automatico(self):
        """Detecta automáticamente el período según la fecha actual"""
        hoy = date.today()
        periodo_encontrado = False
        
        # Primero intentar con la tabla de BD
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT TOP 1 Nombre, Fecha_Inicio, Fecha_Fin
                    FROM Periodo
                    WHERE Fecha_Inicio <= ? AND Fecha_Fin >= ?
                    AND (Estado IS NULL OR Estado != 'Eliminado')
                """, (hoy, hoy))
                
                resultado = cursor.fetchone()
                
                if resultado:
                    nombre = resultado[0]
                    fecha_ini = resultado[1]
                    fecha_fin = resultado[2]
                    
                    # Convertir a string YYYY-MM-DD
                    fecha_ini_str = fecha_ini.strftime("%Y-%m-%d") if hasattr(fecha_ini, 'strftime') else str(fecha_ini)[:10]
                    fecha_fin_str = fecha_fin.strftime("%Y-%m-%d") if hasattr(fecha_fin, 'strftime') else str(fecha_fin)[:10]
                    
                    self.var_periodo.set(nombre)
                    self.var_fecha_inicio.set(fecha_ini_str)
                    self.var_fecha_fin.set(fecha_fin_str)
                    periodo_encontrado = True
                    print(f"✓ Período detectado: {nombre}")
                
                conn.close()
        except Exception as e:
            print(f"Error en BD: {e}")
        
        # Si no encuentra en BD, usar diccionario cargado o valores por defecto
        if not periodo_encontrado and self.periodos_data:
            print(f"Búsqueda en diccionario de períodos...")
            for nombre_periodo, (fecha_ini_str, fecha_fin_str) in self.periodos_data.items():
                # Comparar fechas
                try:
                    f_ini = date.fromisoformat(fecha_ini_str)
                    f_fin = date.fromisoformat(fecha_fin_str)
                    
                    if f_ini <= hoy <= f_fin:
                        self.var_periodo.set(nombre_periodo)
                        self.var_fecha_inicio.set(fecha_ini_str)
                        self.var_fecha_fin.set(fecha_fin_str)
                        periodo_encontrado = True
                        print(f"✓ Período detectado (diccionario): {nombre_periodo}")
                        break
                except:
                    pass
        
        # Si aún no encuentra, usar valores por defecto
        if not periodo_encontrado:
            print(f"⚠ Usando período por defecto para {hoy}")
            self.var_periodo.set("2026-I")
            self.var_fecha_inicio.set("2026-01-01")
            self.var_fecha_fin.set("2026-04-30")

    def filtrar_docentes_por_curso(self, event=None):
        self.var_docente.set("")
        self.combo_docente.set("")
        self.combo_docente.config(values=[])
        self.docentes_data = []
        
        curso_seleccionado = self.var_curso.get()
        if not curso_seleccionado:
            return
            
        id_curso, tipo = self.obtener_id_y_tipo_por_combo(curso_seleccionado, self.cursos_data)
        if not id_curso:
            return
            
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                query = """
                    SELECT DISTINCT d.ID, d.Nombre 
                    FROM Docentes d
                    INNER JOIN Matriculas m ON d.ID = m.ID_Docente
                    WHERE m.ID_Curso = ? AND (m.Estado != 'Eliminado' OR m.Estado IS NULL)
                """
                cursor.execute(query, (id_curso,))
                
                self.docentes_data = cursor.fetchall()
                
                if self.docentes_data:
                    self.combo_docente.config(values=[d[1] for d in self.docentes_data])
                    if len(self.docentes_data) == 1:
                        self.combo_docente.set(self.docentes_data[0][1])
                else:
                    self.combo_docente.set("No matriculado en este curso")
                
                conn.close()
        except Exception as e:
            print(f"Error buscando docente matriculado: {e}")

    def cargar_asignaciones(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT a.ID, 
                           CASE 
                               WHEN a.Tipo_Asignacion = 'CURSO' THEN CONCAT('Curso: ', c.Codigo, ' - ', c.Nombre)
                               WHEN a.Tipo_Asignacion = 'PROGRAMA' THEN CONCAT('Programa: ', p.Codigo, ' - ', p.Nombre)
                               ELSE 'Desconocido'
                           END, 
                           d.Nombre, 
                           a.Periodo, 
                           a.Fecha_Inicio, 
                           a.Fecha_Fin, 
                           a.Estado
                    FROM Asignacion_Docentes a
                    LEFT JOIN Cursos c ON a.ID_Curso = c.ID AND a.Tipo_Asignacion = 'CURSO'
                    LEFT JOIN Programas p ON a.ID_Curso = p.ID AND a.Tipo_Asignacion = 'PROGRAMA'
                    INNER JOIN Docentes d ON a.ID_Docente = d.ID
                    WHERE a.Estado != 'Eliminado'
                    ORDER BY a.ID DESC
                """)
                filas = cursor.fetchall()
                for fila in filas:
                    self.tree.insert("", "end", values=(fila[0], fila[1], fila[2], fila[3] or "", fila[4] or "", fila[5] or "", fila[6]))
                conn.close()
        except Exception as e:
            print(f"Error cargando tabla: {e}")

    # ========== EVENTOS y HELPERS ==========
    
    def autocompletar_fechas(self, event=None):
        """Ya no se usa - el período se detecta automáticamente"""
        pass

    def seleccionar_registro(self, event):
        seleccion = self.tree.selection()
        if seleccion:
            valores = self.tree.item(seleccion[0])['values']
            self.var_id.set(valores[0])
            self.var_curso.set(valores[1])
            
            # --- CORRECCIÓN --- 
            # Forzar la carga de los docentes de ese curso en memoria antes de colocar el registro
            self.filtrar_docentes_por_curso() 
            
            self.var_docente.set(valores[2])
            self.var_periodo.set(valores[3])
            
            # Cargar fechas forzando actualizacion aunque sea readonly
            f_ini = valores[4] if valores[4] != "None" else ""
            f_fin = valores[5] if valores[5] != "None" else ""
            self.var_fecha_inicio.set(f_ini)
            self.var_fecha_fin.set(f_fin)
            
            self.var_estado.set(valores[6])

    def limpiar_formulario(self):
        self.var_id.set("")
        self.var_curso.set("")
        self.var_docente.set("")
        self.var_periodo.set("")
        self.var_fecha_inicio.set("")
        self.var_fecha_fin.set("")
        self.var_estado.set("Activa") 
        
        if hasattr(self, 'combo_periodo'):
            # Detectar automáticamente el período actual
            self.detectar_periodo_automatico()
        if hasattr(self, 'combo_docente'):
            self.combo_docente.set("")
            self.combo_docente.config(values=[])

    def obtener_id_y_tipo_por_combo(self, texto, data_lista):
        for item in data_lista:
            if item[1] == texto:
                return item[0], item[2] 
        return None, None

    def obtener_id_por_combo(self, texto, data_lista):
        for item in data_lista:
            if item[1] == texto:
                return item[0]
        return None

    def refrescar(self):
        # Primero vaciamos todos los campos, luego volvemos a descargar todo de la BD
        self.limpiar_formulario()
        self.cargar_combos()
        self.cargar_asignaciones()

    # ========== ACCIONES CRUD ==========
    def guardar(self):
        id_curso, tipo_asignacion = self.obtener_id_y_tipo_por_combo(self.var_curso.get(), self.cursos_data)
        id_docente = self.obtener_id_por_combo(self.var_docente.get(), self.docentes_data)
        
        if not id_curso or not id_docente:
            messagebox.showerror("Error", "Debe seleccionar un Curso/Programa y un Docente válidos.")
            return

        if not self.var_periodo.get():
            messagebox.showerror("Error", "Debe seleccionar un Período.")
            return

        fecha_ini = self.var_fecha_inicio.get() or None
        fecha_fin = self.var_fecha_fin.get() or None

        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO Asignacion_Docentes (ID_Curso, ID_Docente, Periodo, Fecha_Inicio, Fecha_Fin, Estado, Tipo_Asignacion) 
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (id_curso, id_docente, self.var_periodo.get(), fecha_ini, fecha_fin, self.var_estado.get(), tipo_asignacion))
                
                # Obtener el ID del registro insertado
                cursor.execute("SELECT IDENT_CURRENT('Asignacion_Docentes')")
                id_nuevo = int(cursor.fetchone()[0])
                
                # Importar la clase Validaciones para usar su método de auditoría
                from validaciones import Validaciones
                validador = Validaciones(self.conexion_string)
                validador.registrar_auditoria(conn, "ASI", id_nuevo, "INS", self.usuario)
                
                conn.commit()
                conn.close()
                messagebox.showinfo("Éxito", "Asignación guardada correctamente.")
                self.limpiar_formulario()
                self.cargar_asignaciones()
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar:\n{e}")

    def actualizar(self):
        if not self.var_id.get():
            messagebox.showerror("Error", "Debe seleccionar un registro de la tabla para actualizar.")
            return

        id_curso, tipo_asignacion = self.obtener_id_y_tipo_por_combo(self.var_curso.get(), self.cursos_data)
        id_docente = self.obtener_id_por_combo(self.var_docente.get(), self.docentes_data)
        
        if not id_docente:
            messagebox.showerror("Error", "El docente seleccionado no concuerda con la base de datos o está vacío.")
            return
            
        fecha_ini = self.var_fecha_inicio.get() or None
        fecha_fin = self.var_fecha_fin.get() or None

        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE Asignacion_Docentes 
                    SET ID_Curso=?, ID_Docente=?, Periodo=?, Fecha_Inicio=?, Fecha_Fin=?, Estado=?, Tipo_Asignacion=? 
                    WHERE ID=?
                """, (id_curso, id_docente, self.var_periodo.get(), fecha_ini, fecha_fin, self.var_estado.get(), tipo_asignacion, self.var_id.get()))
                
                # Importar la clase Validaciones para usar su método de auditoría
                from validaciones import Validaciones
                validador = Validaciones(self.conexion_string)
                validador.registrar_auditoria(conn, "ASI", self.var_id.get(), "UPD", self.usuario)
                
                conn.commit()
                conn.close()
                messagebox.showinfo("Éxito", "Asignación actualizada correctamente.")
                self.limpiar_formulario()
                self.cargar_asignaciones()
        except Exception as e:
            messagebox.showerror("Error", f"Error al actualizar:\n{e}")

    def eliminar(self):
        # Tomar el ID directamente de lo que se seleccionó en el Treeview
        seleccion = self.tree.selection()
        if not seleccion:
            messagebox.showwarning("Aviso", "Debe seleccionar un registro en la tabla inferior para eliminar.")
            return
            
        valores = self.tree.item(seleccion[0])['values']
        id_asignacion = valores[0]

        if messagebox.askyesno("Confirmar", f"¿Está seguro de eliminar lógicamente la asignación con ID {id_asignacion}?"):
            try:
                conn = self.conectar()
                if conn:
                    cursor = conn.cursor()
                    cursor.execute("UPDATE Asignacion_Docentes SET Estado = 'Eliminado' WHERE ID = ?", (id_asignacion,))
                    
                    # Importar la clase Validaciones para usar su método de auditoría
                    from validaciones import Validaciones
                    validador = Validaciones(self.conexion_string)
                    validador.registrar_auditoria(conn, "ASI", id_asignacion, "DEL", self.usuario)
                    
                    conn.commit()
                    conn.close()
                    messagebox.showinfo("Éxito", "Asignación eliminada correctamente.")
                    self.limpiar_formulario()
                    self.cargar_asignaciones()
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar:\n{e}")