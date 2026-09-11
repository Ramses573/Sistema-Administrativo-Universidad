#!/usr/bin/env python
# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyodbc
from datetime import datetime, timedelta
import csv

class CentroAuditoria:
    def __init__(self, frame_contenido, conexion_string, usuario="Sistema"):
        self.frame_contenido = frame_contenido
        self.conexion_string = conexion_string
        self.usuario = usuario
        
        # Variables para filtros
        self.var_usuario = tk.StringVar()
        self.var_tabla = tk.StringVar()
        self.var_operacion = tk.StringVar()
        self.var_fecha_desde = tk.StringVar()
        self.var_fecha_hasta = tk.StringVar()
        self.var_busqueda = tk.StringVar()
        
        # Datos
        self.usuarios_data = []
        self.datos_auditoria = []
        
        self.crear_interfaz()
        self.cargar_filtros()
        self.cargar_auditoria()
    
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
        # ===== FRAME DE FILTROS =====
        frame_filtros = tk.LabelFrame(self.frame_contenido, text="Filtros de Búsqueda", 
                                      font=("Arial", 11, "bold"), bg="#f0f0f0")
        frame_filtros.pack(fill="x", padx=10, pady=10)
        
        # Fila 1: Usuario, Tabla, Operación
        tk.Label(frame_filtros, text="Usuario:", bg="#f0f0f0", font=("Arial", 9)).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.combo_usuario = ttk.Combobox(frame_filtros, textvariable=self.var_usuario, width=20, state="readonly")
        self.combo_usuario.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        tk.Label(frame_filtros, text="Tabla:", bg="#f0f0f0", font=("Arial", 9)).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.combo_tabla = ttk.Combobox(frame_filtros, textvariable=self.var_tabla, 
                                       values=["", "DOC", "MAT", "PRO", "CUR", "EST", "ASI"], 
                                       width=15, state="readonly")
        self.combo_tabla.grid(row=0, column=3, padx=5, pady=5, sticky="w")
        
        tk.Label(frame_filtros, text="Operación:", bg="#f0f0f0", font=("Arial", 9)).grid(row=0, column=4, padx=5, pady=5, sticky="w")
        self.combo_operacion = ttk.Combobox(frame_filtros, textvariable=self.var_operacion, 
                                           values=["", "INS", "UPD", "DEL"], 
                                           width=15, state="readonly")
        self.combo_operacion.grid(row=0, column=5, padx=5, pady=5, sticky="w")
        
        # Fila 2: Fechas
        tk.Label(frame_filtros, text="Desde (YYYY-MM-DD):", bg="#f0f0f0", font=("Arial", 9)).grid(row=1, column=0, padx=5, pady=5, sticky="w")
        entry_desde = ttk.Entry(frame_filtros, textvariable=self.var_fecha_desde, width=20)
        entry_desde.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        tk.Label(frame_filtros, text="Hasta (YYYY-MM-DD):", bg="#f0f0f0", font=("Arial", 9)).grid(row=1, column=2, padx=5, pady=5, sticky="w")
        entry_hasta = ttk.Entry(frame_filtros, textvariable=self.var_fecha_hasta, width=20)
        entry_hasta.grid(row=1, column=3, padx=5, pady=5, sticky="w")
        
        tk.Label(frame_filtros, text="Buscar:", bg="#f0f0f0", font=("Arial", 9)).grid(row=1, column=4, padx=5, pady=5, sticky="w")
        entry_busqueda = ttk.Entry(frame_filtros, textvariable=self.var_busqueda, width=20)
        entry_busqueda.grid(row=1, column=5, padx=5, pady=5, sticky="w")
        
        # Fila 3: Botones
        frame_botones_filtros = tk.Frame(frame_filtros, bg="#f0f0f0")
        frame_botones_filtros.grid(row=2, column=0, columnspan=6, pady=10)
        
        tk.Button(frame_botones_filtros, text="Filtrar", width=12, bg="#4a4a6a", fg="white", 
                 font=("Arial", 10), cursor="hand2", command=self.aplicar_filtros).grid(row=0, column=0, padx=5)
        tk.Button(frame_botones_filtros, text="Limpiar Filtros", width=12, bg="#4a4a6a", fg="white", 
                 font=("Arial", 10), cursor="hand2", command=self.limpiar_filtros).grid(row=0, column=1, padx=5)
        tk.Button(frame_botones_filtros, text="Refrescar", width=12, bg="#4a4a6a", fg="white", 
                 font=("Arial", 10), cursor="hand2", command=self.cargar_auditoria).grid(row=0, column=2, padx=5)
        tk.Button(frame_botones_filtros, text="Exportar CSV", width=12, bg="#2d5a2d", fg="white", 
                 font=("Arial", 10), cursor="hand2", command=self.exportar_csv).grid(row=0, column=3, padx=5)
        
        # ===== FRAME DE TABLA =====
        frame_tabla = tk.Frame(self.frame_contenido, bg="#f0f0f0")
        frame_tabla.pack(expand=True, fill="both", padx=10, pady=5)
        
        columnas = ("ID", "ID_Registro", "Tabla", "Operación", "Fecha", "Hora", "Usuario")
        self.tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=15)
        
        anchos = [50, 80, 60, 70, 100, 100, 150]
        for col, ancho in zip(columnas, anchos):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=ancho, anchor="center")
        
        scroll_y = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree.yview)
        scroll_x = ttk.Scrollbar(frame_tabla, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")
        
        frame_tabla.grid_rowconfigure(0, weight=1)
        frame_tabla.grid_columnconfigure(0, weight=1)
        
        # Label de información
        self.label_info = tk.Label(self.frame_contenido, text="", bg="#f0f0f0", font=("Arial", 9), fg="#666666")
        self.label_info.pack(pady=5)
    
    # ========== MÉTODOS FETCH ==========
    def cargar_filtros(self):
        """Carga los valores únicos para los filtros (usuarios)"""
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                
                # Cargar usuarios únicos
                cursor.execute("SELECT DISTINCT Usuario FROM dbo.Auditoria WHERE Usuario IS NOT NULL ORDER BY Usuario")
                self.usuarios_data = [""] + [row[0] for row in cursor.fetchall()]
                self.combo_usuario['values'] = self.usuarios_data
                
                conn.close()
        except Exception as e:
            print(f"Error cargando filtros: {e}")
    
    def cargar_auditoria(self):
        """Carga todos los registros de auditoría"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        try:
            conn = self.conectar()
            if conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT ID, ID_Registro, Tabla, Operacion, Fecha, Hora, Usuario
                    FROM dbo.Auditoria
                    WHERE ID IS NOT NULL
                    ORDER BY ID DESC
                """)
                
                self.datos_auditoria = cursor.fetchall()
                
                for fila in self.datos_auditoria:
                    self.tree.insert("", "end", values=(
                        fila[0], fila[1], fila[2], fila[3], 
                        fila[4] or "", str(fila[5])[:8] if fila[5] else "", fila[6] or ""
                    ))
                
                self.actualizar_info(len(self.datos_auditoria))
                conn.close()
        except Exception as e:
            messagebox.showerror("Error", f"Error cargando auditoría:\n{e}")
    
    def aplicar_filtros(self):
        """Aplicar filtros a los datos cargados"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        usuario_filtro = self.var_usuario.get()
        tabla_filtro = self.var_tabla.get()
        operacion_filtro = self.var_operacion.get()
        fecha_desde_filtro = self.var_fecha_desde.get()
        fecha_hasta_filtro = self.var_fecha_hasta.get()
        busqueda_filtro = self.var_busqueda.get().lower()
        
        registros_filtrados = []
        
        for fila in self.datos_auditoria:
            # Filtro por usuario
            if usuario_filtro and fila[6] != usuario_filtro:
                continue
            
            # Filtro por tabla
            if tabla_filtro and fila[2] != tabla_filtro:
                continue
            
            # Filtro por operación
            if operacion_filtro and fila[3] != operacion_filtro:
                continue
            
            # Filtro por fecha desde
            if fecha_desde_filtro and str(fila[4]) < fecha_desde_filtro:
                continue
            
            # Filtro por fecha hasta
            if fecha_hasta_filtro and str(fila[4]) > fecha_hasta_filtro:
                continue
            
            # Búsqueda en todos los campos
            if busqueda_filtro:
                fila_str = str(fila).lower()
                if busqueda_filtro not in fila_str:
                    continue
            
            registros_filtrados.append(fila)
        
        # Insertar registros filtrados
        for fila in registros_filtrados:
            self.tree.insert("", "end", values=(
                fila[0], fila[1], fila[2], fila[3], 
                fila[4] or "", str(fila[5])[:8] if fila[5] else "", fila[6] or ""
            ))
        
        self.actualizar_info(len(registros_filtrados))
    
    def limpiar_filtros(self):
        """Limpiar todos los filtros"""
        self.var_usuario.set("")
        self.var_tabla.set("")
        self.var_operacion.set("")
        self.var_fecha_desde.set("")
        self.var_fecha_hasta.set("")
        self.var_busqueda.set("")
        self.cargar_auditoria()
    
    def actualizar_info(self, total):
        """Actualizar etiqueta de información"""
        self.label_info.config(text=f"Total de registros: {total}")
    
    def exportar_csv(self):
        """Exportar datos actuales a CSV"""
        if not self.tree.get_children():
            messagebox.showwarning("Advertencia", "No hay datos para exportar.")
            return
        
        archivo = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"auditoria_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
        
        if not archivo:
            return
        
        try:
            with open(archivo, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                
                # Encabezados
                writer.writerow(["ID", "ID_Registro", "Tabla", "Operación", "Fecha", "Hora", "Usuario"])
                
                # Datos
                for item in self.tree.get_children():
                    valores = self.tree.item(item)['values']
                    writer.writerow(valores)
            
            messagebox.showinfo("Éxito", f"Datos exportados correctamente a:\n{archivo}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar:\n{e}")