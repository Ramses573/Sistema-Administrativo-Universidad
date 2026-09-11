import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import pyodbc
import os
from menu_principal import MenuPrincipal

# Obtener el directorio del script actual
directorio_actual = os.path.dirname(os.path.abspath(__file__))

# Crear ventana principal
ventana = tk.Tk()
ventana.title("Ventana de Acceso")
ventana.geometry("500x500")
ventana.resizable(False, False)
ventana.update_idletasks()
ventana_x = (ventana.winfo_screenwidth() // 2) - (500 // 2)
ventana_y = (ventana.winfo_screenheight() // 2) - (500 // 2)
ventana.geometry(f"+{ventana_x}+{ventana_y}")

# ========== IMAGEN DE FONDO ==========
# Cargar imagen de fondo
ruta_fondo = os.path.join(directorio_actual, "fotos", "fondo_login.jpg")

try:
    img_fondo = Image.open(ruta_fondo)
    img_fondo = img_fondo.resize((500, 500), Image.LANCZOS)
    foto_fondo = ImageTk.PhotoImage(img_fondo)
    
    # Label con la imagen de fondo
    label_fondo = tk.Label(ventana, image=foto_fondo)
    label_fondo.image = foto_fondo
    label_fondo.place(x=0, y=0, relwidth=1, relheight=1)
except:
    # Si no hay imagen, usar color de fondo
    ventana.configure(bg="lightblue")

# ========== FRAME CENTRAL SEMI-TRANSPARENTE ==========
frame_central = tk.Frame(ventana, bg="#1a1a2e", bd=2, relief="ridge")
frame_central.place(relx=0.5, rely=0.5, anchor="center", width=350, height=420)

# Etiqueta de título
titulo = tk.Label(
    frame_central,
    text="Acceso al Sistema",
    font=("Arial Black", 16),
    bg="#1a1a2e",
    fg="white"
)
titulo.pack(pady=(15, 10))

# Frame para mostrar foto
frame_foto = tk.LabelFrame(
    frame_central, 
    text="Foto de Perfil", 
    bg="#1a1a2e", 
    fg="white",
    font=("Arial", 10), 
    labelanchor="n"
)
frame_foto.pack(pady=10)

# Placeholder inicial
img_placeholder = Image.new("RGB", (100, 100), color="lightgray")
foto_placeholder = ImageTk.PhotoImage(img_placeholder)
lbl_foto = tk.Label(frame_foto, image=foto_placeholder, bg="#1a1a2e")
lbl_foto.image = foto_placeholder
lbl_foto.pack(padx=10, pady=10)

# Campos de usuario y contraseña
lbl_usuario = tk.Label(frame_central, text="Usuario:", bg="#1a1a2e", fg="white", font=("Arial", 11))
lbl_usuario.pack()
entry_usuario = tk.Entry(frame_central, font=("Arial", 12), width=25)
entry_usuario.pack(pady=5)

lbl_password = tk.Label(frame_central, text="Contraseña:", bg="#1a1a2e", fg="white", font=("Arial", 11))
lbl_password.pack()
entry_password = tk.Entry(frame_central, show="*", font=("Arial", 12), width=25)
entry_password.pack(pady=5)

# Diccionario de fotos por usuario
fotos_usuarios = {
    "administrador": ("Administrador", os.path.join(directorio_actual, "fotos", "admin.jpg")),
    "matricula": ("Matricula", os.path.join(directorio_actual, "fotos", "matricula.jpg")),
    "auditor": ("Auditor", os.path.join(directorio_actual, "fotos", "auditor.jpg")),
    "invitado": ("Invitado", os.path.join(directorio_actual, "fotos", "invitado.jpg")),

}

def mostrar_foto(ruta_foto):
    try:
        if not ruta_foto or not os.path.exists(ruta_foto):
            img = Image.new("RGB", (100, 100), color="lightgray")
        else:
            img = Image.open(ruta_foto)
            img = img.resize((100, 100), Image.LANCZOS)
        foto = ImageTk.PhotoImage(img)
        lbl_foto.config(image=foto)
        lbl_foto.image = foto
    except Exception as e:
        print(f"Error cargando imagen: {e}")

def abrir_menu(usuario, password):
    ventana.destroy()
    root = tk.Tk()
    MenuPrincipal(root, usuario, password)  # evita warning: "app is not accessed"
    root.mainloop()

def iniciar_sesion():
    usuario = entry_usuario.get().strip()
    password = entry_password.get().strip()

    if not usuario or not password:
        messagebox.showwarning("Aviso", "Debe ingresar usuario y contraseña.")
        return

    try:
        # Conectarse con credenciales válidas de SQL Server
        conn = pyodbc.connect(os.getenv(
            "UNIVERSIDAD_CONNECTION_STRING",
            "DRIVER={SQL Server};SERVER=localhost\\SQLEXPRESS;DATABASE=Universidad;Trusted_Connection=yes;"
        ))
        cursor = conn.cursor()

        try:
            # Validar el usuario y contraseña en la tabla
            cursor.execute("SELECT Tipo_Usuario, Estado_Usuario FROM Usuarios1 WHERE Usuario=? AND Nombre_Usuario=?", (usuario, password))
            fila = cursor.fetchone()

            if fila:
                tipo, estado = fila
                if estado == 1:
                    if usuario.lower() in fotos_usuarios:
                        rol, ruta_foto = fotos_usuarios[usuario.lower()]
                        mostrar_foto(ruta_foto)
                        mensaje = f"¡Bienvenido {usuario}!\nRol: {rol}"
                    else:
                        mostrar_foto(None)
                        mensaje = f"¡Bienvenido {usuario}!\nTipo: {tipo}"
                    
                    # Ocultar los campos de entrada
                    lbl_usuario.pack_forget()
                    entry_usuario.pack_forget()
                    lbl_password.pack_forget()
                    entry_password.pack_forget()
                    frame_botones.pack_forget()
                    
                    # Crear label con el mensaje visible
                    lbl_mensaje = tk.Label(
                        frame_central,
                        text=mensaje,
                        font=("Arial", 13, "bold"),
                        bg="#4a4a6a",
                        fg="#FFD700",
                        wraplength=300,
                        pady=20,
                        relief="raised",
                        bd=2
                    )
                    lbl_mensaje.pack(pady=20, padx=20, fill="x")
                    
                    conn.close()
                    ventana.update()  # Actualizar la pantalla para mostrar cambios
                    # Esperar 2 segundos y abrir menú
                    ventana.after(2000, lambda: abrir_menu(usuario, password))
                    return
                else:
                    messagebox.showwarning("Acceso denegado", "El usuario está inactivo en la tabla.")
            else:
                messagebox.showerror("Error", "Usuario o contraseña incorrectos.")

        except Exception as ex2:
            messagebox.showerror("Error", f"Error al validar: {str(ex2)}")

        conn.close()

    except Exception as e:
        messagebox.showerror("Error de conexión", f"No se pudo conectar a la base de datos:\n{str(e)}")

def cancelar():
    ventana.destroy()

# Botones
frame_botones = tk.Frame(frame_central, bg="#1a1a2e")
frame_botones.pack(pady=20)

btn_ingresar = tk.Button(
    frame_botones, 
    text="Ingresar", 
    font=("Arial", 11, "bold"), 
    bg="#4a4a6a", 
    fg="white",
    width=10,
    cursor="hand2",
    command=iniciar_sesion
)
btn_ingresar.grid(row=0, column=0, padx=10)

btn_cancelar = tk.Button(
    frame_botones, 
    text="Cancelar", 
    font=("Arial", 11, "bold"), 
    bg="#8b0000", 
    fg="white",
    width=10,
    cursor="hand2",
    command=cancelar
)
btn_cancelar.grid(row=0, column=1, padx=10)

ventana.mainloop()
