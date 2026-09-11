import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyodbc
from datetime import date
import csv
from tkcalendar import DateEntry
from validaciones import Validaciones

class GestionAsistencias:
    def __init__(self, frame_contenido, conexion_string, usuario="Sistema"):
        self.frame_contenido = frame_contenido
        self.conexion_string = conexion_string
        self.usuario = usuario
        self.validador = Validaciones(conexion_string) # Instancia de validaciones

        # Variables
        self.var_curso = tk.StringVar()
        # Nota: var_fecha ya no es necesaria porque usamos DateEntry
        
        # Datos en memoria
        self.cursos_data = []      # (ID_Curso, Nombre_Completo)
        self.alumnos_actuales = [] # Alumnos cargados en la tabla

        self.crear_interfaz()
        self.cargar_cursos()

    def conectar(self):
        try:
            return pyodbc.connect(self.conexion_string)
        except Exception as e:
            messagebox.showerror("Error de conexión", f"No se pudo conectar:\n{e}")
            return None

    def crear_interfaz(self):
        # --- FRAME SUPERIOR (Filtros) ---
        frame_filtros = tk.LabelFrame(self.frame_contenido, text="Filtros de Asistencia", font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_filtros.pack(fill="x", padx=10, pady=10)

        tk.Label(frame_filtros, text="Curso/Programa:", bg="#f0f0f0", font=("Arial", 10)).grid(row=0, column=0, padx=10, pady=10, sticky="e")
        self.combo_curso = ttk.Combobox(frame_filtros, textvariable=self.var_curso, width=50, state="readonly")
        self.combo_curso.grid(row=0, column=1, padx=10, pady=10)
        self.combo_curso.bind("<<ComboboxSelected>>", self.cargar_alumnos_matriculados)

        tk.Label(frame_filtros, text="Fecha:", bg="#f0f0f0", font=("Arial", 10)).grid(row=0, column=2, padx=10, pady=10, sticky="e")
        
        # Calendario que bloquea fechas futuras
        self.calendario = DateEntry(
            frame_filtros, 
            width=12, 
            background='darkblue', 
            foreground='white', 
            borderwidth=2,
            date_pattern='y-mm-dd',
            maxdate=date.today() # Bloquea visualmente fechas futuras
        )
        self.calendario.grid(row=0, column=3, padx=10, pady=10)

        btn_buscar = tk.Button(frame_filtros, text="Buscar Asistencia Guardada", bg="#4a4a6a", fg="white", cursor="hand2", command=self.buscar_asistencia_existente)
        btn_buscar.grid(row=0, column=4, padx=15)

        # --- FRAME CENTRAL (Tabla de Alumnos) ---
        frame_tabla = tk.LabelFrame(self.frame_contenido, text="Lista de Alumnos", font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_tabla.pack(expand=True, fill="both", padx=10, pady=5)

        columnas = ("ID_Estudiante", "Nombre del Estudiante", "Estado (Doble Clic para cambiar)")
        self.tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=15)

        self.tree.heading("ID_Estudiante", text="ID")
        self.tree.heading("Nombre del Estudiante", text="Nombre del Estudiante")
        self.tree.heading("Estado (Doble Clic para cambiar)", text="Estado Actual")

        self.tree.column("ID_Estudiante", width=50, anchor="center")
        self.tree.column("Nombre del Estudiante", width=350, anchor="center")
        self.tree.column("Estado (Doble Clic para cambiar)", width=200, anchor="center")

        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll_y.set)

        self.tree.pack(side="left", expand=True, fill="both", padx=(10, 0), pady=10)
        scroll_y.pack(side="right", fill="y", padx=(0, 10), pady=10)

        # Evento para cambiar el estado al hacer doble clic
        self.tree.bind("<Double-1>", self.cambiar_estado_asistencia)

        # --- FRAME INFERIOR (Botones) ---
        frame_botones = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_botones.pack(fill="x", padx=10, pady=10)

        tk.Button(frame_botones, text="Guardar Toda la Lista", width=20, bg="#4a4a6a", fg="white", font=("Arial", 11, "bold"), cursor="hand2", command=self.guardar_asistencia).pack(side="right", padx=10)
        tk.Button(frame_botones, text="Generar Planilla", width=20, bg="#2d8b4e", fg="white", font=("Arial", 11, "bold"), cursor="hand2", command=self.generar_planilla).pack(side="right", padx=10)
        tk.Label(frame_botones, text="*Haz doble clic sobre un alumno para cambiar rápido entre Presente/Ausente/Tardanza", bg="#f0f0f0", fg="gray", font=("Arial", 9, "italic")).pack(side="left", padx=10)

    # ========== MÉTODOS ==========

    def cargar_cursos(self):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                self.cursos_data = []
                
                cursor.execute("SELECT ID, CONCAT('Curso: ', Codigo, ' - ', Nombre) FROM Cursos WHERE Estado != 'Eliminado' OR Estado IS NULL")
                for c in cursor.fetchall():
                    self.cursos_data.append((c[0], c[1]))
                    
                cursor.execute("SELECT ID, CONCAT('Programa: ', Codigo, ' - ', Nombre) FROM Programas WHERE Estado != 'Eliminado' OR Estado IS NULL")
                for p in cursor.fetchall():
                    self.cursos_data.append((p[0], p[1]))

                self.combo_curso['values'] = [c[1] for c in self.cursos_data]
                conn.close()
        except Exception as e:
            print(f"Error cargando cursos: {e}")

    def obtener_id_curso(self):
        seleccion = self.var_curso.get()
        for idx, nombre in self.cursos_data:
            if nombre == seleccion:
                return idx
        return None

    def cargar_alumnos_matriculados(self, event=None):
        self.tree.delete(*self.tree.get_children())
        id_curso = self.obtener_id_curso()
        if not id_curso: return

        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                query = """
                    SELECT e.ID, e.Nombre 
                    FROM Estudiantes e
                    INNER JOIN Matriculas m ON e.ID = m.ID_Estudiante
                    WHERE m.ID_Curso = ? AND (m.Estado != 'Eliminado' OR m.Estado IS NULL)
                    ORDER BY e.Nombre ASC
                """
                cursor.execute(query, (id_curso,))
                
                for fila in cursor.fetchall():
                    self.tree.insert("", "end", values=(fila[0], fila[1], "Presente"))
                
                conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los alumnos:\n{e}")

    def cambiar_estado_asistencia(self, event):
        seleccion = self.tree.selection()
        if not seleccion: return
        
        item = seleccion[0]
        valores_actuales = list(self.tree.item(item, "values"))
        estado_actual = valores_actuales[2]
        nombre_estudiante = valores_actuales[1]

        # Lógica rotativa con protección para justificados
        if estado_actual == "Presente":
            nuevo_estado = "Ausente"
        elif estado_actual == "Ausente":
            nuevo_estado = "Tardanza"
        elif estado_actual == "Tardanza":
            # ---> CONFIRMACIÓN CONTRA ACCIDENTES <---
            respuesta = messagebox.askyesno("Confirmar Justificativo", f"¿El estudiante '{nombre_estudiante}' tiene un justificativo válido?\n\nAl oprimir 'Sí', quedará como Justificado.")
            if respuesta:
                nuevo_estado = "Justificado"
            else:
                nuevo_estado = "Presente" # reinicia el ciclo si fue por error
        else:
            nuevo_estado = "Presente"

        self.tree.item(item, values=(valores_actuales[0], valores_actuales[1], nuevo_estado))

    def guardar_asistencia(self):
        id_curso = self.obtener_id_curso()
        fecha = self.calendario.get_date().strftime("%Y-%m-%d")
        items = self.tree.get_children()
        
        # Extraer una lista de todos los estados actuales visualizados
        estados_visuales = [self.tree.item(item, "values")[2] for item in items]

        # ---> INVOCAMOS LA CLASE VALIDACIONES <---
        es_valido, errores, resumen_asistencia = self.validador.validar_guardado_asistencia(fecha, id_curso, estados_visuales)

        # Si hay errores en las reglas, detiene el guardado
        if not es_valido:
            mensaje_errores = "\n".join(errores)
            messagebox.showerror("No se puede guardar", mensaje_errores)
            return

        # Si es válido, despliega el resumen y pide confirmación global final
        respuesta = messagebox.askyesno("Confirmar Inserción", resumen_asistencia)
        if not respuesta: return

        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                cursor.execute("DELETE FROM Asistencias WHERE ID_Curso = ? AND Fecha = ?", (id_curso, fecha))
                
                for item in items:
                    val = self.tree.item(item, "values")
                    id_estudiante = val[0]
                    estado = val[2]
                    
                    cursor.execute("""
                        INSERT INTO Asistencias (ID_Curso, ID_Estudiante, Fecha, Estado_Asistencia)
                        VALUES (?, ?, ?, ?)
                    """, (id_curso, id_estudiante, fecha, estado))
                
                # Registrar auditoría - una entrada por curso y fecha como resumen
                self.validador.registrar_auditoria(conn, "ASI", id_curso, "INS", self.usuario)
                
                conn.commit()
                conn.close()
                messagebox.showinfo("Éxito", "Asistencia guardada masivamente de forma correcta.")
        except Exception as e:
            messagebox.showerror("Error al guardar", str(e))

    def buscar_asistencia_existente(self):
        id_curso = self.obtener_id_curso()
        fecha = self.calendario.get_date().strftime("%Y-%m-%d")
        if not id_curso or not fecha:
            messagebox.showwarning("Aviso", "Seleccione un curso y escriba una fecha.")
            return

        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                query = """
                    SELECT a.ID_Estudiante, e.Nombre, a.Estado_Asistencia
                    FROM Asistencias a
                    INNER JOIN Estudiantes e ON a.ID_Estudiante = e.ID
                    WHERE a.ID_Curso = ? AND a.Fecha = ?
                """
                cursor.execute(query, (id_curso, fecha))
                
                resultados = cursor.fetchall()
                if resultados:
                    self.tree.delete(*self.tree.get_children())
                    for r in resultados:
                        self.tree.insert("", "end", values=(r[0], r[1], r[2]))
                    messagebox.showinfo("Datos encontrados", "Se cargó la asistencia guardada previamente para esta fecha.")
                else:
                    messagebox.showinfo("Sin registros", "No hay asistencia guardada para esta fecha. Puede proceder a registrar una nueva.")
                    self.cargar_alumnos_matriculados()
                
                conn.close()
        except Exception as e:
            messagebox.showerror("Error de búsqueda", str(e))

    def generar_planilla(self):
        registros = self.tree.get_children()
        
        if not registros:
            messagebox.showwarning("Aviso", "No hay datos en la tabla para exportar. Cargue un curso primero.")
            return

        curso_seleccionado = self.var_curso.get()
        fecha_actual = self.calendario.get_date().strftime("%Y-%m-%d")
        
        nombre_sugerido = f"Planilla_Asistencia_{fecha_actual}.csv"

        ruta_archivo = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile=nombre_sugerido,
            title="Guardar Planilla de Asistencia",
            filetypes=[("Archivos CSV", "*.csv"), ("Todos los archivos", "*.*")]
        )

        if not ruta_archivo:  
            return

        try:
            with open(ruta_archivo, mode='w', newline='', encoding='utf-8-sig') as archivo_csv:
                writer = csv.writer(archivo_csv, delimiter=';') 
                
                writer.writerow(["REPORTE DE ASISTENCIA"])
                writer.writerow(["Curso/Programa:", curso_seleccionado])
                writer.writerow(["Fecha:", fecha_actual])
                writer.writerow([]) 
                
                writer.writerow(["ID", "Nombre del Estudiante", "Estado de Asistencia"])

                for item in registros:
                    valores = self.tree.item(item, "values")
                    writer.writerow(valores)
            
            messagebox.showinfo("Éxito", f"La planilla se generó correctamente en:\n{ruta_archivo}")

        except Exception as e:
            messagebox.showerror("Error al exportar", f"Ocurrió un problema al guardar el archivo:\n{e}")