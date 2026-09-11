import tkinter as tk
from tkinter import ttk, messagebox
import pyodbc
import os
from matriculas import Matriculas
from asigdocentes import AsignacionDocentes
from asistencias import GestionAsistencias
from auditoria import CentroAuditoria
from validaciones import Validaciones

class MenuPrincipal:
    def __init__(self, root, usuario, password):
        self.root = root
        self.usuario = usuario  # <-- ESTO DEBE ESTAR
        self.password = password
        self.conexion_string = os.getenv(
            "UNIVERSIDAD_CONNECTION_STRING",
            "DRIVER={SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=Universidad;Trusted_Connection=yes;"
        )
        self.validador = Validaciones(self.conexion_string)  # Instancia del validador para auditoría

        self.root.title("Sistema Administrativo Docente – Menú Moderno")
        self.root.geometry("1100x600")
        self.root.configure(bg="#f0f0f0")
        self.root.resizable(True, True)

        # Frame izquierdo (Menú lateral)
        self.frame_menu = tk.Frame(self.root, bg="#1a1a2e", width=220)
        self.frame_menu.pack(side="left", fill="y")
        self.frame_menu.pack_propagate(False)

        # Ícono centrado
        self.label_icono = tk.Label(
            self.frame_menu,
            text="🖥️",
            font=("Segoe UI Emoji", 28),
            bg="#1a1a2e",
            fg="white"
        )
        self.label_icono.pack(pady=(20, 5), fill="x")

        # Título del menú centrado
        self.label_titulo = tk.Label(
            self.frame_menu,
            text="MENÚ PRINCIPAL",
            font=("Arial", 13, "bold"),
            bg="#1a1a2e",
            fg="white"
        )
        self.label_titulo.pack(pady=(0, 5), fill="x")

        # Mostrar usuario logueado
        self.label_usuario = tk.Label(
            self.frame_menu,
            text=f"Usuario: {usuario}",
            font=("Arial", 9),
            bg="#1a1a2e",
            fg="#aaaaaa"
        )
        self.label_usuario.pack(pady=(0, 20), fill="x")

        opciones_menu = [
            "Mantenimiento",
            "Matrículas",
            "Asistencias",
            "Asignación Docentes"
        ]
        
        # Agregar Auditoría solo si el usuario es auditor
        if usuario.lower() == "auditor":
            opciones_menu.append("Auditoría")

        for opcion in opciones_menu:
            btn = tk.Button(
                self.frame_menu,
                text=opcion,
                font=("Arial", 10),
                width=20,
                bg="#2d2d44",
                fg="white",
                activebackground="#3d3d5c",
                activeforeground="white",
                relief="groove",
                cursor="hand2",
                command=lambda op=opcion: self.abrir_opcion(op)
            )
            btn.pack(pady=4)

        btn_salir = tk.Button(
            self.frame_menu,
            text="Cerrar Sesión",
            font=("Arial", 10),
            width=20,
            bg="#8b0000",
            fg="white",
            activebackground="#a00000",
            activeforeground="white",
            relief="groove",
            cursor="hand2",
            command=self.cerrar_sesion
        )
        btn_salir.pack(side="bottom", pady=20)

        self.frame_contenido = tk.Frame(self.root, bg="#f0f0f0")
        self.frame_contenido.pack(side="right", expand=True, fill="both")

        # Variables para Docentes
        self.var_id = tk.StringVar()
        self.var_identificacion = tk.StringVar()
        self.var_nombre = tk.StringVar()
        self.var_profesion = tk.StringVar()
        self.var_correo = tk.StringVar()
        self.var_telefono = tk.StringVar()
        self.var_estado = tk.StringVar()

        # Variables para Cursos
        self.var_curso_id = tk.StringVar()
        self.var_curso_codigo = tk.StringVar()
        self.var_curso_nombre = tk.StringVar()
        self.var_curso_creditos = tk.StringVar()
        self.var_curso_cupo = tk.StringVar()
        self.var_curso_precio = tk.StringVar()
        self.var_curso_estado = tk.StringVar()

        # Variables para Estudiantes
        self.var_est_id = tk.StringVar()
        self.var_est_carne = tk.StringVar()
        self.var_est_nombre = tk.StringVar()
        self.var_est_correo = tk.StringVar()
        self.var_est_telefono = tk.StringVar()
        self.var_est_estado = tk.StringVar()

        # Variables para Programas
        self.var_prog_id = tk.StringVar()
        self.var_prog_codigo = tk.StringVar()
        self.var_prog_nombre = tk.StringVar()
        self.var_prog_tipo = tk.StringVar()
        self.var_prog_estado = tk.StringVar()

        self.validador = Validaciones(self.conexion_string)

        self.abrir_opcion("Mantenimiento")

    # ========== MÉTODOS DE CONEXIÓN ==========
    def conectar(self):
        try:
            conn = pyodbc.connect(self.conexion_string)
            return conn
        except Exception as e:
            messagebox.showerror("Error de conexión", f"No se pudo conectar:\n{e}")
            return None

    # ========== MÉTODOS CRUD DOCENTES ==========
    def obtener_docentes(self):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT ID, Identificacion, Nombre, Profesion, Correo, Telefono, Estado 
                    FROM Docentes 
                    WHERE Estado != 'Eliminado' OR Estado IS NULL
                    ORDER BY ID DESC
                """)
                resultados = cursor.fetchall()
                conn.close()
                return resultados
        except Exception as e:
            print(f"Error al obtener docentes: {e}")
        return []

    def verificar_identificacion_existe(self, identificacion):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM Docentes WHERE Identificacion = ? AND (Estado != 'Eliminado' OR Estado IS NULL)", (identificacion,))
                resultado = cursor.fetchone()[0]
                conn.close()
                return resultado > 0
        except Exception as e:
            print(f"Error al verificar: {e}")
        return False

    def insertar_docente(self, identificacion, nombre, profesion, correo, telefono, estado):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO Docentes (Identificacion, Nombre, Profesion, Correo, Telefono, Estado)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (identificacion, nombre, profesion, correo, telefono, estado))
                
                # Obtener el ID del registro insertado
                cursor.execute("SELECT IDENT_CURRENT('Docentes')")
                id_nuevo = int(cursor.fetchone()[0])
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "DOC", id_nuevo, "INS", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al insertar docente: {e}")
            messagebox.showerror("Error", f"Error al insertar:\n{e}")
        return False

    def actualizar_docente_db(self, id, identificacion, nombre, profesion, correo, telefono, estado):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE Docentes 
                    SET Identificacion = ?, Nombre = ?, Profesion = ?, 
                        Correo = ?, Telefono = ?, Estado = ?
                    WHERE ID = ?
                """, (identificacion, nombre, profesion, correo, telefono, estado, id))
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "DOC", id, "UPD", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al actualizar docente: {e}")
            messagebox.showerror("Error", f"Error al actualizar:\n{e}")
        return False

    def eliminar_docente_db(self, id):
        """Borrado lógico - cambia el estado a Eliminado"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE Docentes SET Estado = 'Eliminado' WHERE ID = ?", (id,))
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "DOC", id, "DEL", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al eliminar docente: {e}")
            messagebox.showerror("Error", f"Error al eliminar:\n{e}")
        return False

    # ========== MÉTODOS CRUD CURSOS ==========
    def obtener_cursos(self):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT ID, Codigo, Nombre, Creditos, Cupo, Precio, Estado 
                    FROM Cursos 
                    WHERE Estado != 'Eliminado' OR Estado IS NULL
                    ORDER BY ID DESC
                """)
                resultados = cursor.fetchall()
                conn.close()
                return resultados
        except Exception as e:
            print(f"Error al obtener cursos: {e}")
        return []

    def verificar_codigo_curso_existe(self, codigo):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM Cursos WHERE Codigo = ? AND (Estado != 'Eliminado' OR Estado IS NULL)", (codigo,))
                resultado = cursor.fetchone()[0]
                conn.close()
                return resultado > 0
        except Exception as e:
            print(f"Error al verificar: {e}")
        return False

    def insertar_curso(self, codigo, nombre, creditos, cupo, precio, estado):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO Cursos (Codigo, Nombre, Creditos, Cupo, Precio, Estado)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (codigo, nombre, creditos, cupo, precio, estado))
                
                # Obtener el ID del registro insertado
                cursor.execute("SELECT IDENT_CURRENT('Cursos')")
                id_nuevo = int(cursor.fetchone()[0])
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "CUR", id_nuevo, "INS", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al insertar curso: {e}")
            messagebox.showerror("Error", f"Error al insertar:\n{e}")
        return False

    def actualizar_curso_db(self, id, codigo, nombre, creditos, cupo, precio, estado):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE Cursos 
                    SET Codigo = ?, Nombre = ?, Creditos = ?, Cupo = ?, Precio = ?, Estado = ?
                    WHERE ID = ?
                """, (codigo, nombre, creditos, cupo, precio, estado, id))
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "CUR", id, "UPD", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al actualizar curso: {e}")
            messagebox.showerror("Error", f"Error al actualizar:\n{e}")
        return False

    def eliminar_curso_db(self, id):
        """Borrado lógico - cambia el estado a Eliminado"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE Cursos SET Estado = 'Eliminado' WHERE ID = ?", (id,))
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "CUR", id, "DEL", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al eliminar curso: {e}")
            messagebox.showerror("Error", f"Error al eliminar:\n{e}")
        return False

    # ========== MÉTODOS CRUD ESTUDIANTES ==========
    def obtener_estudiantes(self):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT ID, Carne, Nombre, Correo, Telefono, Estado 
                    FROM Estudiantes 
                    WHERE Estado != 'Eliminado' OR Estado IS NULL
                    ORDER BY ID DESC
                """)
                resultados = cursor.fetchall()
                conn.close()
                return resultados
        except Exception as e:
            print(f"Error al obtener estudiantes: {e}")
        return []

    def verificar_carne_existe(self, carne):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM Estudiantes WHERE Carne = ? AND (Estado != 'Eliminado' OR Estado IS NULL)", (carne,))
                resultado = cursor.fetchone()[0]
                conn.close()
                return resultado > 0
        except Exception as e:
            print(f"Error al verificar: {e}")
        return False

    def insertar_estudiante(self, carne, nombre, correo, telefono, estado):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO Estudiantes (Carne, Nombre, Correo, Telefono, Estado)
                    VALUES (?, ?, ?, ?, ?)
                """, (carne, nombre, correo, telefono, estado))
                
                # Obtener el ID del registro insertado
                cursor.execute("SELECT IDENT_CURRENT('Estudiantes')")
                id_nuevo = int(cursor.fetchone()[0])
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "EST", id_nuevo, "INS", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al insertar estudiante: {e}")
            messagebox.showerror("Error", f"Error al insertar:\n{e}")
        return False

    def actualizar_estudiante_db(self, id, carne, nombre, correo, telefono, estado):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE Estudiantes 
                    SET Carne = ?, Nombre = ?, Correo = ?, Telefono = ?, Estado = ?
                    WHERE ID = ?
                """, (carne, nombre, correo, telefono, estado, id))
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "EST", id, "UPD", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al actualizar estudiante: {e}")
            messagebox.showerror("Error", f"Error al actualizar:\n{e}")
        return False

    def eliminar_estudiante_db(self, id):
        """Borrado lógico - cambia el estado a Eliminado"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE Estudiantes SET Estado = 'Eliminado' WHERE ID = ?", (id,))
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "EST", id, "DEL", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al eliminar estudiante: {e}")
            messagebox.showerror("Error", f"Error al eliminar:\n{e}")
        return False

    # ========== MÉTODOS CRUD PROGRAMAS ==========
    def obtener_programas(self):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT ID, Codigo, Nombre, Tipo, Estado 
                    FROM Programas 
                    WHERE Estado != 'Eliminado' OR Estado IS NULL
                    ORDER BY ID DESC
                """)
                resultados = cursor.fetchall()
                conn.close()
                return resultados
        except Exception as e:
            print(f"Error al obtener programas: {e}")
        return []

    def verificar_codigo_programa_existe(self, codigo):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM Programas WHERE Codigo = ? AND (Estado != 'Eliminado' OR Estado IS NULL)", (codigo,))
                resultado = cursor.fetchone()[0]
                conn.close()
                return resultado > 0
        except Exception as e:
            print(f"Error al verificar: {e}")
        return False

    def insertar_programa(self, codigo, nombre, tipo, estado):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO Programas (Codigo, Nombre, Tipo, Estado)
                    VALUES (?, ?, ?, ?)
                """, (codigo, nombre, tipo, estado))
                
                # Obtener el ID del registro insertado
                cursor.execute("SELECT IDENT_CURRENT('Programas')")
                id_nuevo = int(cursor.fetchone()[0])
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "PRO", id_nuevo, "INS", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al insertar programa: {e}")
            messagebox.showerror("Error", f"Error al insertar:\n{e}")
        return False

    def actualizar_programa_db(self, id, codigo, nombre, tipo, estado):
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE Programas 
                    SET Codigo = ?, Nombre = ?, Tipo = ?, Estado = ?
                    WHERE ID = ?
                """, (codigo, nombre, tipo, estado, id))
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "PRO", id, "UPD", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al actualizar programa: {e}")
            messagebox.showerror("Error", f"Error al actualizar:\n{e}")
        return False

    def eliminar_programa_db(self, id):
        """Borrado lógico - cambia el estado a Eliminado"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE Programas SET Estado = 'Eliminado' WHERE ID = ?", (id,))
                
                # Registrar auditoría
                self.validador.registrar_auditoria(conn, "PRO", id, "DEL", self.usuario)
                
                conn.commit()
                conn.close()
                return True
        except Exception as e:
            print(f"Error al eliminar programa: {e}")
            messagebox.showerror("Error", f"Error al eliminar:\n{e}")
        return False

    # ========== MÉTODOS DE NAVEGACIÓN ==========
    def cerrar_sesion(self):
        confirmacion = messagebox.askyesno("Cerrar Sesión", "¿Está seguro de cerrar sesión?")
        if confirmacion:
            self.root.destroy()
            import subprocess
            import sys
            subprocess.Popen([sys.executable, "login.py"])

    def abrir_opcion(self, opcion):
        for widget in self.frame_contenido.winfo_children():
            widget.destroy()

        if opcion == "Mantenimiento":
            self.mostrar_mantenimiento()
        elif opcion == "Matrículas":
            self.modulo_matriculas = Matriculas(
                self.frame_contenido,
                self.conexion_string,
                self.usuario  
            )
        elif opcion == "Asistencias":  # <============== AQUÍ ESTÁ EL CÓDIGO AGREGADO PARA ASISTENCIAS
            self.modulo_asistencias = GestionAsistencias(
                self.frame_contenido,
                self.conexion_string,
                self.usuario
            )
        elif opcion == "Asignación Docentes":
            self.modulo_asigdocentes = AsignacionDocentes(
                self.frame_contenido,
                self.conexion_string,
                self.usuario
            )
        elif opcion == "Auditoría":
            # Validar que solo el auditor puede acceder
            if self.usuario.lower() != "auditor":
                messagebox.showerror("Acceso Denegado", "Solo el auditor puede acceder a este módulo")
                return
            
            self.modulo_auditoria = CentroAuditoria(
                self.frame_contenido,
                self.conexion_string,
                self.usuario
            )
        else:
            tk.Label(
                self.frame_contenido,
                text=f"Sección: {opcion}",
                font=("Arial", 16, "bold"),
                bg="#f0f0f0"
            ).pack(pady=50)
            tk.Label(
                self.frame_contenido,
                text="(En construcción)",
                font=("Arial", 12),
                bg="#f0f0f0",
                fg="gray"
            ).pack()

    def mostrar_mantenimiento(self):
        self.notebook = ttk.Notebook(self.frame_contenido)
        self.notebook.pack(expand=True, fill="both", padx=10, pady=10)

        self.tab_docentes = tk.Frame(self.notebook, bg="#f0f0f0")
        self.tab_cursos = tk.Frame(self.notebook, bg="#f0f0f0")
        self.tab_estudiantes = tk.Frame(self.notebook, bg="#f0f0f0")
        self.tab_programas = tk.Frame(self.notebook, bg="#f0f0f0")

        self.notebook.add(self.tab_docentes, text="  Docentes  ")
        self.notebook.add(self.tab_cursos, text="  Cursos  ")
        self.notebook.add(self.tab_estudiantes, text="  Estudiantes  ")
        self.notebook.add(self.tab_programas, text="  Programas  ")

        self.crear_formulario_docentes()
        self.crear_formulario_cursos()
        self.crear_formulario_estudiantes()
        self.crear_formulario_programas()

    # ========== FORMULARIO DOCENTES ==========
    def crear_formulario_docentes(self):
        frame_principal = tk.Frame(self.tab_docentes, bg="#f0f0f0")
        frame_principal.pack(expand=True, fill="both", padx=10, pady=10)

        frame_formulario = tk.LabelFrame(frame_principal, text="Formulario", font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_formulario.pack(side="left", fill="y", padx=(0, 10), pady=5)

        campos = [
            ("ID:", self.var_id, True),
            ("Identificación:", self.var_identificacion, False),
            ("Nombre:", self.var_nombre, False),
            ("Profesión:", self.var_profesion, False),
            ("Correo:", self.var_correo, False),
            ("Teléfono:", self.var_telefono, False),
        ]

        for i, (label, variable, readonly) in enumerate(campos):
            tk.Label(frame_formulario, text=label, bg="#f0f0f0", font=("Arial", 10)).grid(row=i, column=0, sticky="w", padx=10, pady=8)
            entry = tk.Entry(frame_formulario, textvariable=variable, width=30, font=("Arial", 10))
            entry.grid(row=i, column=1, padx=10, pady=8)
            if readonly:
                entry.config(state="readonly")

        tk.Label(frame_formulario, text="Estado:", bg="#f0f0f0", font=("Arial", 10)).grid(row=6, column=0, sticky="w", padx=10, pady=8)
        estados = ["Activo", "Inactivo", "Vacaciones", "Suspendido"]
        self.combo_estado = ttk.Combobox(frame_formulario, textvariable=self.var_estado, values=estados, width=27, font=("Arial", 10), state="readonly")
        self.combo_estado.grid(row=6, column=1, padx=10, pady=8)
        self.combo_estado.set("Activo")

        frame_botones = tk.Frame(frame_formulario, bg="#f0f0f0")
        frame_botones.grid(row=7, column=0, columnspan=2, pady=20)

        tk.Button(frame_botones, text="Nuevo", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.nuevo_docente).grid(row=0, column=0, padx=5)
        tk.Button(frame_botones, text="Guardar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.guardar_docente).grid(row=0, column=1, padx=5)
        tk.Button(frame_botones, text="Actualizar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.actualizar_docente).grid(row=0, column=2, padx=5)
        tk.Button(frame_botones, text="Eliminar", width=10, bg="#8b0000", fg="white", font=("Arial", 10), cursor="hand2", command=self.eliminar_docente).grid(row=0, column=3, padx=5)

        frame_grid = tk.Frame(frame_principal, bg="#f0f0f0")
        frame_grid.pack(side="right", expand=True, fill="both")

        columnas = ("ID", "Identificación", "Nombre", "Profesión", "Correo", "Teléfono", "Estado")
        self.tree_docentes = ttk.Treeview(frame_grid, columns=columnas, show="headings", height=15)

        anchos = [40, 100, 150, 150, 180, 100, 80]
        for col, ancho in zip(columnas, anchos):
            self.tree_docentes.heading(col, text=col)
            self.tree_docentes.column(col, width=ancho, anchor="center")

        scroll_y = ttk.Scrollbar(frame_grid, orient="vertical", command=self.tree_docentes.yview)
        scroll_x = ttk.Scrollbar(frame_grid, orient="horizontal", command=self.tree_docentes.xview)
        self.tree_docentes.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree_docentes.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        frame_grid.grid_rowconfigure(0, weight=1)
        frame_grid.grid_columnconfigure(0, weight=1)

        self.tree_docentes.bind("<<TreeviewSelect>>", self.seleccionar_docente)
        self.cargar_docentes()

    def cargar_docentes(self):
        for item in self.tree_docentes.get_children():
            self.tree_docentes.delete(item)
        docentes = self.obtener_docentes()
        for docente in docentes:
            valores = (
                str(docente[0]),
                str(docente[1]),
                str(docente[2]),
                str(docente[3]) if docente[3] else "",
                str(docente[4]) if docente[4] else "",
                str(docente[5]) if docente[5] else "",
                str(docente[6]) if docente[6] else "Activo"
            )
            self.tree_docentes.insert("", "end", values=valores)

    def seleccionar_docente(self, event):
        seleccion = self.tree_docentes.selection()
        if seleccion:
            item = self.tree_docentes.item(seleccion[0])
            valores = item["values"]
            self.var_id.set(str(valores[0]))
            self.var_identificacion.set(str(valores[1]))
            self.var_nombre.set(str(valores[2]))
            self.var_profesion.set(str(valores[3]))
            self.var_correo.set(str(valores[4]))
            self.var_telefono.set(str(valores[5]))
            self.var_estado.set(str(valores[6]))

    def nuevo_docente(self):
        self.var_id.set("")
        self.var_identificacion.set("")
        self.var_nombre.set("")
        self.var_profesion.set("")
        self.var_correo.set("")
        self.var_telefono.set("")
        self.var_estado.set("Activo")

    def guardar_docente(self):
        # Validar todos los campos usando la clase Validaciones
        es_valido, errores = self.validador.validar_docente_completo(
            self.var_identificacion.get(),
            self.var_nombre.get(),
            self.var_correo.get(),
            self.var_telefono.get(),
            self.var_id.get()  # ID actual para permitir mantener la misma identificación
        )
        
        # Si hay errores, mostrarlos y detener
        if not es_valido:
            messagebox.showerror("Errores de validación", "\n".join(errores))
            return
        
        # Si todo es válido, guardar
        resultado = self.insertar_docente(
            self.var_identificacion.get(), self.var_nombre.get(), self.var_profesion.get(),
            self.var_correo.get(), self.var_telefono.get(), self.var_estado.get()
        )
        if resultado:
            messagebox.showinfo("Éxito", "Docente guardado correctamente")
            self.nuevo_docente()
            self.cargar_docentes()

    def actualizar_docente(self):
        if not self.var_id.get():
            messagebox.showwarning("Advertencia", "Seleccione un docente para actualizar")
            return
        
        # Validar todos los campos usando la clase Validaciones
        es_valido, errores = self.validador.validar_docente_completo(
            self.var_identificacion.get(),
            self.var_nombre.get(),
            self.var_correo.get(),
            self.var_telefono.get(),
            self.var_id.get()  # ID actual para permitir mantener la misma identificación
        )
        
        # Si hay errores, mostrarlos y detener
        if not es_valido:
            messagebox.showerror("Errores de validación", "\n".join(errores))
            return
        
        resultado = self.actualizar_docente_db(
            self.var_id.get(), self.var_identificacion.get(), self.var_nombre.get(),
            self.var_profesion.get(), self.var_correo.get(), self.var_telefono.get(), self.var_estado.get()
        )
        if resultado:
            messagebox.showinfo("Éxito", "Docente actualizado correctamente")
            self.nuevo_docente()
            self.cargar_docentes()

    def eliminar_docente(self):
        if not self.var_id.get():
            messagebox.showwarning("Advertencia", "Seleccione un docente para eliminar")
            return
        confirmacion = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este docente?")
        if confirmacion:
            resultado = self.eliminar_docente_db(self.var_id.get())
            if resultado:
                messagebox.showinfo("Éxito", "Docente eliminado correctamente")
                self.nuevo_docente()
                self.cargar_docentes()

    # ========== FORMULARIO CURSOS ==========
    def crear_formulario_cursos(self):
        frame_principal = tk.Frame(self.tab_cursos, bg="#f0f0f0")
        frame_principal.pack(expand=True, fill="both", padx=10, pady=10)

        frame_formulario = tk.LabelFrame(frame_principal, text="Formulario", font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_formulario.pack(side="left", fill="y", padx=(0, 10), pady=5)

        campos = [
            ("ID:", self.var_curso_id, True),
            ("Código:", self.var_curso_codigo, False),
            ("Nombre:", self.var_curso_nombre, False),
            ("Créditos:", self.var_curso_creditos, False),
            ("Cupo:", self.var_curso_cupo, False),
            ("Precio (CRC):", self.var_curso_precio, False),
        ]

        for i, (label, variable, readonly) in enumerate(campos):
            tk.Label(frame_formulario, text=label, bg="#f0f0f0", font=("Arial", 10)).grid(row=i, column=0, sticky="w", padx=10, pady=8)
            entry = tk.Entry(frame_formulario, textvariable=variable, width=30, font=("Arial", 10))
            entry.grid(row=i, column=1, padx=10, pady=8)
            if readonly:
                entry.config(state="readonly")

        tk.Label(frame_formulario, text="Estado:", bg="#f0f0f0", font=("Arial", 10)).grid(row=6, column=0, sticky="w", padx=10, pady=8)
        estados = ["Activo", "Inactivo", "Suspendido"]
        self.combo_estado_curso = ttk.Combobox(frame_formulario, textvariable=self.var_curso_estado, values=estados, width=27, font=("Arial", 10), state="readonly")
        self.combo_estado_curso.grid(row=6, column=1, padx=10, pady=8)
        self.combo_estado_curso.set("Activo")

        frame_botones = tk.Frame(frame_formulario, bg="#f0f0f0")
        frame_botones.grid(row=7, column=0, columnspan=2, pady=20)

        tk.Button(frame_botones, text="Nuevo", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.nuevo_curso).grid(row=0, column=0, padx=5)
        tk.Button(frame_botones, text="Guardar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.guardar_curso).grid(row=0, column=1, padx=5)
        tk.Button(frame_botones, text="Actualizar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.actualizar_curso).grid(row=0, column=2, padx=5)
        tk.Button(frame_botones, text="Eliminar", width=10, bg="#8b0000", fg="white", font=("Arial", 10), cursor="hand2", command=self.eliminar_curso).grid(row=0, column=3, padx=5)

        frame_grid = tk.Frame(frame_principal, bg="#f0f0f0")
        frame_grid.pack(side="right", expand=True, fill="both")

        columnas = ("ID", "Código", "Nombre", "Créditos", "Cupo", "Precio", "Estado")
        self.tree_cursos = ttk.Treeview(frame_grid, columns=columnas, show="headings", height=15)

        anchos = [40, 80, 200, 70, 60, 80, 80]
        for col, ancho in zip(columnas, anchos):
            self.tree_cursos.heading(col, text=col)
            self.tree_cursos.column(col, width=ancho, anchor="center")

        scroll_y = ttk.Scrollbar(frame_grid, orient="vertical", command=self.tree_cursos.yview)
        scroll_x = ttk.Scrollbar(frame_grid, orient="horizontal", command=self.tree_cursos.xview)
        self.tree_cursos.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree_cursos.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        frame_grid.grid_rowconfigure(0, weight=1)
        frame_grid.grid_columnconfigure(0, weight=1)

        self.tree_cursos.bind("<<TreeviewSelect>>", self.seleccionar_curso)
        self.cargar_cursos()

    def cargar_cursos(self):
        for item in self.tree_cursos.get_children():
            self.tree_cursos.delete(item)
        cursos = self.obtener_cursos()
        for curso in cursos:
            valores = (
                str(curso[0]),
                str(curso[1]),
                str(curso[2]),
                str(curso[3]),
                str(curso[4]),
                str(curso[5]),
                str(curso[6])
            )
            self.tree_cursos.insert("", "end", values=valores)

    def seleccionar_curso(self, event):
        seleccion = self.tree_cursos.selection()
        if seleccion:
            item = self.tree_cursos.item(seleccion[0])
            valores = item["values"]
            self.var_curso_id.set(str(valores[0]))
            self.var_curso_codigo.set(str(valores[1]))
            self.var_curso_nombre.set(str(valores[2]))
            self.var_curso_creditos.set(str(valores[3]))
            self.var_curso_cupo.set(str(valores[4]))
            self.var_curso_precio.set(str(valores[5]))
            self.var_curso_estado.set(str(valores[6]))

    def nuevo_curso(self):
        self.var_curso_id.set("")
        self.var_curso_codigo.set("")
        self.var_curso_nombre.set("")
        self.var_curso_creditos.set("")
        self.var_curso_cupo.set("")
        self.var_curso_precio.set("0.00")
        self.var_curso_estado.set("Activo")

    def guardar_curso(self):
        if not self.var_curso_codigo.get() or not self.var_curso_nombre.get():
            messagebox.showwarning("Advertencia", "Código y Nombre son obligatorios")
            return
        if self.verificar_codigo_curso_existe(self.var_curso_codigo.get()):
            messagebox.showwarning("Advertencia", "Este Código ya está registrado")
            return

        try:
            creditos = int(self.var_curso_creditos.get()) if self.var_curso_creditos.get() else 0
            cupo = int(self.var_curso_cupo.get()) if self.var_curso_cupo.get() else 0
            precio = float(self.var_curso_precio.get()) if self.var_curso_precio.get() else 0.00
        except ValueError:
            messagebox.showwarning("Advertencia", "Créditos, Cupo y Precio deben ser números válidos")
            return

        resultado = self.insertar_curso(
            self.var_curso_codigo.get(), self.var_curso_nombre.get(),
            creditos, cupo, precio, self.var_curso_estado.get()
        )
        if resultado:
            messagebox.showinfo("Éxito", "Curso guardado correctamente")
            self.nuevo_curso()
            self.cargar_cursos()

    def actualizar_curso(self):
        if not self.var_curso_id.get():
            messagebox.showwarning("Advertencia", "Seleccione un curso para actualizar")
            return

        try:
            creditos = int(self.var_curso_creditos.get()) if self.var_curso_creditos.get() else 0
            cupo = int(self.var_curso_cupo.get()) if self.var_curso_cupo.get() else 0
            precio = float(self.var_curso_precio.get()) if self.var_curso_precio.get() else 0.00
        except ValueError:
            messagebox.showwarning("Advertencia", "Créditos, Cupo y Precio deben ser números válidos")
            return

        resultado = self.actualizar_curso_db(
            self.var_curso_id.get(), self.var_curso_codigo.get(), self.var_curso_nombre.get(),
            creditos, cupo, precio, self.var_curso_estado.get()
        )
        if resultado:
            messagebox.showinfo("Éxito", "Curso actualizado correctamente")
            self.cargar_cursos()

    def eliminar_curso(self):
        if not self.var_curso_id.get():
            messagebox.showwarning("Advertencia", "Seleccione un curso para eliminar")
            return
        confirmacion = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este curso?")
        if confirmacion:
            resultado = self.eliminar_curso_db(self.var_curso_id.get())
            if resultado:
                messagebox.showinfo("Éxito", "Curso eliminado correctamente")
                self.nuevo_curso()
                self.cargar_cursos()

    # ========== FORMULARIO ESTUDIANTES ==========
    def crear_formulario_estudiantes(self):
        frame_principal = tk.Frame(self.tab_estudiantes, bg="#f0f0f0")
        frame_principal.pack(expand=True, fill="both", padx=10, pady=10)

        frame_formulario = tk.LabelFrame(frame_principal, text="Formulario", font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_formulario.pack(side="left", fill="y", padx=(0, 10), pady=5)

        campos = [
            ("ID:", self.var_est_id, True),
            ("Carné:", self.var_est_carne, False),
            ("Nombre:", self.var_est_nombre, False),
            ("Correo:", self.var_est_correo, False),
            ("Teléfono:", self.var_est_telefono, False),
        ]

        for i, (label, variable, readonly) in enumerate(campos):
            tk.Label(frame_formulario, text=label, bg="#f0f0f0", font=("Arial", 10)).grid(row=i, column=0, sticky="w", padx=10, pady=8)
            entry = tk.Entry(frame_formulario, textvariable=variable, width=30, font=("Arial", 10))
            entry.grid(row=i, column=1, padx=10, pady=8)
            if readonly:
                entry.config(state="readonly")

        tk.Label(frame_formulario, text="Estado:", bg="#f0f0f0", font=("Arial", 10)).grid(row=5, column=0, sticky="w", padx=10, pady=8)
        estados = ["Activo", "Inactivo", "Vacaciones", "Suspendido"]
        self.combo_estado_est = ttk.Combobox(frame_formulario, textvariable=self.var_est_estado, values=estados, width=27, font=("Arial", 10), state="readonly")
        self.combo_estado_est.grid(row=5, column=1, padx=10, pady=8)
        self.combo_estado_est.set("Activo")

        frame_botones = tk.Frame(frame_formulario, bg="#f0f0f0")
        frame_botones.grid(row=6, column=0, columnspan=2, pady=20)

        tk.Button(frame_botones, text="Nuevo", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.nuevo_estudiante).grid(row=0, column=0, padx=5)
        tk.Button(frame_botones, text="Guardar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.guardar_estudiante).grid(row=0, column=1, padx=5)
        tk.Button(frame_botones, text="Actualizar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.actualizar_estudiante).grid(row=0, column=2, padx=5)
        tk.Button(frame_botones, text="Eliminar", width=10, bg="#8b0000", fg="white", font=("Arial", 10), cursor="hand2", command=self.eliminar_estudiante).grid(row=0, column=3, padx=5)

        frame_grid = tk.Frame(frame_principal, bg="#f0f0f0")
        frame_grid.pack(side="right", expand=True, fill="both")

        columnas = ("ID", "Carné", "Nombre", "Correo", "Teléfono", "Estado")
        self.tree_estudiantes = ttk.Treeview(frame_grid, columns=columnas, show="headings", height=15)

        anchos = [40, 100, 150, 200, 100, 80]
        for col, ancho in zip(columnas, anchos):
            self.tree_estudiantes.heading(col, text=col)
            self.tree_estudiantes.column(col, width=ancho, anchor="center")

        scroll_y = ttk.Scrollbar(frame_grid, orient="vertical", command=self.tree_estudiantes.yview)
        scroll_x = ttk.Scrollbar(frame_grid, orient="horizontal", command=self.tree_estudiantes.xview)
        self.tree_estudiantes.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree_estudiantes.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        frame_grid.grid_rowconfigure(0, weight=1)
        frame_grid.grid_columnconfigure(0, weight=1)

        self.tree_estudiantes.bind("<<TreeviewSelect>>", self.seleccionar_estudiante)
        self.cargar_estudiantes()

    def cargar_estudiantes(self):
        for item in self.tree_estudiantes.get_children():
            self.tree_estudiantes.delete(item)
        estudiantes = self.obtener_estudiantes()
        for estudiante in estudiantes:
            valores = (
                str(estudiante[0]),
                str(estudiante[1]),
                str(estudiante[2]),
                str(estudiante[3]) if estudiante[3] else "",
                str(estudiante[4]) if estudiante[4] else "",
                str(estudiante[5]) if estudiante[5] else "Activo"
            )
            self.tree_estudiantes.insert("", "end", values=valores)

    def seleccionar_estudiante(self, event):
        seleccion = self.tree_estudiantes.selection()
        if seleccion:
            item = self.tree_estudiantes.item(seleccion[0])
            valores = item["values"]
            self.var_est_id.set(str(valores[0]))
            self.var_est_carne.set(str(valores[1]))
            self.var_est_nombre.set(str(valores[2]))
            self.var_est_correo.set(str(valores[3]))
            self.var_est_telefono.set(str(valores[4]))
            self.var_est_estado.set(str(valores[5]))

    def nuevo_estudiante(self):
        self.var_est_id.set("")
        self.var_est_carne.set("")
        self.var_est_nombre.set("")
        self.var_est_correo.set("")
        self.var_est_telefono.set("")
        self.var_est_estado.set("Activo")

    def guardar_estudiante(self):
        # Validar todos los campos usando la clase Validaciones
        es_valido, errores = self.validador.validar_estudiante_completo(
            self.var_est_carne.get(),
            self.var_est_nombre.get(),
            self.var_est_correo.get(),
            self.var_est_telefono.get()
        )
        
        # Si hay errores, mostrarlos y detener
        if not es_valido:
            messagebox.showerror("Error de validación", "\n".join(errores))
            return
        
        # Si todo es válido, guardar
        resultado = self.insertar_estudiante(
            self.var_est_carne.get(), self.var_est_nombre.get(),
            self.var_est_correo.get(), self.var_est_telefono.get(), self.var_est_estado.get()
        )
        if resultado:
            messagebox.showinfo("Éxito", "Estudiante guardado correctamente")
            self.cargar_estudiantes()
            self.nuevo_estudiante()

    def actualizar_estudiante(self):
        if not self.var_est_id.get():
            messagebox.showwarning("Advertencia", "Seleccione un estudiante para actualizar")
            return

        resultado = self.actualizar_estudiante_db(
            self.var_est_id.get(), self.var_est_carne.get(), self.var_est_nombre.get(),
            self.var_est_correo.get(), self.var_est_telefono.get(), self.var_est_estado.get()
        )
        if resultado:
            messagebox.showinfo("Éxito", "Estudiante actualizado correctamente")
            self.cargar_estudiantes()

    def eliminar_estudiante(self):
        if not self.var_est_id.get():
            messagebox.showwarning("Advertencia", "Seleccione un estudiante para eliminar")
            return
        confirmacion = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este estudiante?")
        if confirmacion:
            resultado = self.eliminar_estudiante_db(self.var_est_id.get())
            if resultado:
                messagebox.showinfo("Éxito", "Estudiante eliminado correctamente")
                self.nuevo_estudiante()
                self.cargar_estudiantes()

    # ========== FORMULARIO PROGRAMAS ==========
    def crear_formulario_programas(self):
        frame_principal = tk.Frame(self.tab_programas, bg="#f0f0f0")
        frame_principal.pack(expand=True, fill="both", padx=10, pady=10)

        frame_formulario = tk.LabelFrame(frame_principal, text="Formulario", font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_formulario.pack(side="left", fill="y", padx=(0, 10), pady=5)

        # Campo Código
        tk.Label(frame_formulario, text="Código:", bg="#f0f0f0", font=("Arial", 10)).grid(row=0, column=0, sticky="w", padx=10, pady=8)
        tk.Entry(frame_formulario, textvariable=self.var_prog_codigo, width=30, font=("Arial", 10)).grid(row=0, column=1, padx=10, pady=8)

        # Campo Nombre
        tk.Label(frame_formulario, text="Nombre:", bg="#f0f0f0", font=("Arial", 10)).grid(row=1, column=0, sticky="w", padx=10, pady=8)
        tk.Entry(frame_formulario, textvariable=self.var_prog_nombre, width=30, font=("Arial", 10)).grid(row=1, column=1, padx=10, pady=8)

        # Campo Tipo (ComboBox)
        tk.Label(frame_formulario, text="Tipo:", bg="#f0f0f0", font=("Arial", 10)).grid(row=2, column=0, sticky="w", padx=10, pady=8)
        tipos = ["Curso", "Programa", "Diplomado", "Técnico", "Bachillerato", "Maestría"]
        self.combo_tipo_prog = ttk.Combobox(frame_formulario, textvariable=self.var_prog_tipo, values=tipos, width=27, font=("Arial", 10), state="readonly")
        self.combo_tipo_prog.grid(row=2, column=1, padx=10, pady=8)
        self.combo_tipo_prog.set("Curso")

        # Campo Estado (ComboBox)
        tk.Label(frame_formulario, text="Estado:", bg="#f0f0f0", font=("Arial", 10)).grid(row=3, column=0, sticky="w", padx=10, pady=8)
        estados = ["Activo", "Inactivo", "Suspendido"]
        self.combo_estado_prog = ttk.Combobox(frame_formulario, textvariable=self.var_prog_estado, values=estados, width=27, font=("Arial", 10), state="readonly")
        self.combo_estado_prog.grid(row=3, column=1, padx=10, pady=8)
        self.combo_estado_prog.set("Activo")

        # Frame Botones
        frame_botones = tk.Frame(frame_formulario, bg="#f0f0f0")
        frame_botones.grid(row=4, column=0, columnspan=2, pady=20)

        tk.Button(frame_botones, text="Nuevo", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.nuevo_programa).grid(row=0, column=0, padx=5)
        tk.Button(frame_botones, text="Guardar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.guardar_programa).grid(row=0, column=1, padx=5)
        tk.Button(frame_botones, text="Actualizar", width=10, bg="#4a4a6a", fg="white", font=("Arial", 10), cursor="hand2", command=self.actualizar_programa).grid(row=0, column=2, padx=5)
        tk.Button(frame_botones, text="Eliminar", width=10, bg="#8b0000", fg="white", font=("Arial", 10), cursor="hand2", command=self.eliminar_programa).grid(row=0, column=3, padx=5)

        # Frame Grid/Tabla
        frame_grid = tk.Frame(frame_principal, bg="#f0f0f0")
        frame_grid.pack(side="right", expand=True, fill="both")

        columnas = ("ID", "Código", "Nombre", "Tipo", "Estado")
        self.tree_programas = ttk.Treeview(frame_grid, columns=columnas, show="headings", height=15)

        anchos = [40, 100, 200, 100, 80]
        for col, ancho in zip(columnas, anchos):
            self.tree_programas.heading(col, text=col)
            self.tree_programas.column(col, width=ancho, anchor="center")

        scroll_y = ttk.Scrollbar(frame_grid, orient="vertical", command=self.tree_programas.yview)
        scroll_x = ttk.Scrollbar(frame_grid, orient="horizontal", command=self.tree_programas.xview)
        self.tree_programas.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tree_programas.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        frame_grid.grid_rowconfigure(0, weight=1)
        frame_grid.grid_columnconfigure(0, weight=1)

        self.tree_programas.bind("<<TreeviewSelect>>", self.seleccionar_programa)
        self.cargar_programas()

    def cargar_programas(self):
        for item in self.tree_programas.get_children():
            self.tree_programas.delete(item)
        programas = self.obtener_programas()
        for programa in programas:
            valores = (
                str(programa[0]),
                str(programa[1]),
                str(programa[2]),
                str(programa[3]) if programa[3] else "Curso",
                str(programa[4]) if programa[4] else "Activo"
            )
            self.tree_programas.insert("", "end", values=valores)

    def seleccionar_programa(self, event):
        seleccion = self.tree_programas.selection()
        if seleccion:
            item = self.tree_programas.item(seleccion[0])
            valores = item["values"]
            self.var_prog_id.set(str(valores[0]))
            self.var_prog_codigo.set(str(valores[1]))
            self.var_prog_nombre.set(str(valores[2]))
            self.var_prog_tipo.set(str(valores[3]))
            self.var_prog_estado.set(str(valores[4]))

    def nuevo_programa(self):
        self.var_prog_id.set("")
        self.var_prog_codigo.set("")
        self.var_prog_nombre.set("")
        self.var_prog_tipo.set("Curso")
        self.var_prog_estado.set("Activo")

    def guardar_programa(self):
        if not self.var_prog_codigo.get() or not self.var_prog_nombre.get():
            messagebox.showwarning("Advertencia", "Código y Nombre son obligatorios")
            return
        if self.verificar_codigo_programa_existe(self.var_prog_codigo.get()):
            messagebox.showwarning("Advertencia", "Este Código ya está registrado")
            return

        resultado = self.insertar_programa(
            self.var_prog_codigo.get(), self.var_prog_nombre.get(),
            self.var_prog_tipo.get(), self.var_prog_estado.get()
        )
        if resultado:
            messagebox.showinfo("Éxito", "Programa guardado correctamente")
            self.nuevo_programa()
            self.cargar_programas()

    def actualizar_programa(self):
        if not self.var_prog_id.get():
            messagebox.showwarning("Advertencia", "Seleccione un programa para actualizar")
            return

        resultado = self.actualizar_programa_db(
            self.var_prog_id.get(), self.var_prog_codigo.get(), self.var_prog_nombre.get(),
            self.var_prog_tipo.get(), self.var_prog_estado.get()
        )
        if resultado:
            messagebox.showinfo("Éxito", "Programa actualizado correctamente")
            self.cargar_programas()

    def eliminar_programa(self):
        if not self.var_prog_id.get():
            messagebox.showwarning("Advertencia", "Seleccione un programa para eliminar")
            return
        confirmacion = messagebox.askyesno("Confirmar", "¿Está seguro de eliminar este programa?")
        if confirmacion:
            resultado = self.eliminar_programa_db(self.var_prog_id.get())
            if resultado:
                messagebox.showinfo("Éxito", "Programa eliminado correctamente")
                self.nuevo_programa()
                self.cargar_programas()


if __name__ == "__main__":
    root = tk.Tk()
    app = MenuPrincipal(root, "administrador", "password")
    root.mainloop()
