import tkinter as tk
from tkinter import messagebox
import hashlib
import json
import os
import re
from datetime import datetime

ARCHIVO_USUARIOS = "usuarios.json"


def cargar_usuarios():
    if os.path.exists(ARCHIVO_USUARIOS):
        with open(ARCHIVO_USUARIOS, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def guardar_usuarios(usuarios):
    with open(ARCHIVO_USUARIOS, "w", encoding="utf-8") as f:
        json.dump(usuarios, f, ensure_ascii=False, indent=4)


def hash_contrasena(contrasena):
    return hashlib.sha256(contrasena.encode()).hexdigest()


def validar_email(email):
    return bool(re.match(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', email))


def validar_contrasena(contrasena):
    if len(contrasena) < 8:
        return False, "Minimo 8 caracteres"
    if not re.search(r'[A-Z]', contrasena):
        return False, "Debe tener al menos una mayuscula"
    if not re.search(r'[a-z]', contrasena):
        return False, "Debe tener al menos una minuscula"
    if not re.search(r'[0-9]', contrasena):
        return False, "Debe tener al menos un numero"
    return True, "Valida"


class SistemaLogin:
    def __init__(self):
        self.usuarios = cargar_usuarios()
        self.usuario_actual = None

        self.root = tk.Tk()
        self.root.title("Sistema de Login - Registro de Usuarios")
        self.root.geometry("400x350")
        self.root.configure(bg="#e8f0fe")
        self.root.resizable(False, False)

        self.mostrar_login()

    def limpiar_ventana(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def mostrar_login(self):
        self.limpiar_ventana()

        tk.Label(self.root, text="INICIO DE SESION", font=("Arial", 16, "bold"),
                 bg="#e8f0fe", fg="#1a237e").pack(pady=20)

        tk.Label(self.root, text="Usuario:", bg="#e8f0fe", font=("Arial", 10)).pack()
        self.entry_usuario = tk.Entry(self.root, width=30, font=("Arial", 10))
        self.entry_usuario.pack(pady=5)

        tk.Label(self.root, text="Contrasena:", bg="#e8f0fe", font=("Arial", 10)).pack()
        self.entry_contrasena = tk.Entry(self.root, show="*", width=30, font=("Arial", 10))
        self.entry_contrasena.pack(pady=5)

        frame_botones = tk.Frame(self.root, bg="#e8f0fe")
        frame_botones.pack(pady=20)

        tk.Button(frame_botones, text="Ingresar", bg="#4CAF50", fg="white",
                  font=("Arial", 10, "bold"), width=12, command=self.iniciar_sesion).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_botones, text="Registrarse", bg="#2196F3", fg="white",
                  font=("Arial", 10, "bold"), width=12, command=self.mostrar_registro).pack(side=tk.LEFT, padx=5)

        tk.Label(self.root, text="No tienes cuenta? Registrate aqui", bg="#e8f0fe",
                 fg="#1565c0", cursor="hand2", font=("Arial", 8)).pack()

    def mostrar_registro(self):
        self.limpiar_ventana()

        tk.Label(self.root, text="REGISTRO DE USUARIO", font=("Arial", 14, "bold"),
                 bg="#e8f0fe", fg="#1a237e").pack(pady=15)

        tk.Label(self.root, text="Nombre completo:", bg="#e8f0fe").pack()
        self.entry_nombre_reg = tk.Entry(self.root, width=30)
        self.entry_nombre_reg.pack(pady=3)

        tk.Label(self.root, text="Email:", bg="#e8f0fe").pack()
        self.entry_email_reg = tk.Entry(self.root, width=30)
        self.entry_email_reg.pack(pady=3)

        tk.Label(self.root, text="Usuario:", bg="#e8f0fe").pack()
        self.entry_usuario_reg = tk.Entry(self.root, width=30)
        self.entry_usuario_reg.pack(pady=3)

        tk.Label(self.root, text="Contrasena:", bg="#e8f0fe").pack()
        self.entry_pass_reg = tk.Entry(self.root, show="*", width=30)
        self.entry_pass_reg.pack(pady=3)

        self.label_estado = tk.Label(self.root, text="", bg="#e8f0fe", fg="gray", font=("Arial", 8))
        self.label_estado.pack()

        self.entry_pass_reg.bind("<KeyRelease>", self.verificar_fortaleza)

        frame_botones = tk.Frame(self.root, bg="#e8f0fe")
        frame_botones.pack(pady=15)

        tk.Button(frame_botones, text="Registrar", bg="#4CAF50", fg="white",
                  font=("Arial", 10, "bold"), width=12, command=self.registrar_usuario).pack(side=tk.LEFT, padx=5)
        tk.Button(frame_botones, text="Volver", bg="#757575", fg="white",
                  font=("Arial", 10, "bold"), width=12, command=self.mostrar_login).pack(side=tk.LEFT, padx=5)

    def verificar_fortaleza(self, event=None):
        contrasena = self.entry_pass_reg.get()
        valida, msg = validar_contrasena(contrasena)
        if not contrasena:
            self.label_estado.config(text="", fg="gray")
        elif valida:
            self.label_estado.config(text="Contrasena fuerte", fg="green")
        else:
            self.label_estado.config(text=msg, fg="red")

    def registrar_usuario(self):
        nombre = self.entry_nombre_reg.get().strip()
        email = self.entry_email_reg.get().strip()
        usuario = self.entry_usuario_reg.get().strip()
        contrasena = self.entry_pass_reg.get()

        if not all([nombre, email, usuario, contrasena]):
            messagebox.showerror("Error", "Todos los campos son obligatorios")
            return

        if not validar_email(email):
            messagebox.showerror("Error", "Email no valido")
            return

        if usuario in self.usuarios:
            messagebox.showerror("Error", "El usuario ya existe")
            return

        valida, msg = validar_contrasena(contrasena)
        if not valida:
            messagebox.showerror("Error", f"Contrasena debil: {msg}")
            return

        self.usuarios[usuario] = {
            "nombre": nombre,
            "email": email,
            "contrasena": hash_contrasena(contrasena),
            "fecha_registro": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        guardar_usuarios(self.usuarios)
        messagebox.showinfo("Exito", "Usuario registrado correctamente")
        self.mostrar_login()

    def iniciar_sesion(self):
        usuario = self.entry_usuario.get().strip()
        contrasena = self.entry_contrasena.get()

        if usuario not in self.usuarios:
            messagebox.showerror("Error", "Usuario no encontrado")
            return

        if self.usuarios[usuario]["contrasena"] != hash_contrasena(contrasena):
            messagebox.showerror("Error", "Contrasena incorrecta")
            return

        self.usuario_actual = usuario
        self.mostrar_panel()

    def mostrar_panel(self):
        self.limpiar_ventana()

        usuario = self.usuarios[self.usuario_actual]

        tk.Label(self.root, text="PANEL DE USUARIO", font=("Arial", 16, "bold"),
                 bg="#e8f0fe", fg="#1a237e").pack(pady=20)

        frame_info = tk.LabelFrame(self.root, text="Informacion de la cuenta", bg="#e8f0fe",
                                    font=("Arial", 10, "bold"))
        frame_info.pack(padx=20, pady=10, fill="x")

        tk.Label(frame_info, text=f"Nombre: {usuario['nombre']}", bg="#e8f0fe",
                 font=("Arial", 10)).pack(anchor="w", padx=10, pady=2)
        tk.Label(frame_info, text=f"Email: {usuario['email']}", bg="#e8f0fe",
                 font=("Arial", 10)).pack(anchor="w", padx=10, pady=2)
        tk.Label(frame_info, text=f"Registro: {usuario['fecha_registro']}", bg="#e8f0fe",
                 font=("Arial", 10)).pack(anchor="w", padx=10, pady=2)

        frame_acciones = tk.Frame(self.root, bg="#e8f0fe")
        frame_acciones.pack(pady=20)

        tk.Button(frame_acciones, text="Cambiar Contrasena", bg="#FF9800", fg="white",
                  font=("Arial", 10, "bold"), width=18, command=self.cambiar_contrasena).pack(pady=5)
        tk.Button(frame_acciones, text="Ver Todos los Usuarios", bg="#2196F3", fg="white",
                  font=("Arial", 10, "bold"), width=18, command=self.ver_usuarios).pack(pady=5)
        tk.Button(frame_acciones, text="Cerrar Sesion", bg="#f44336", fg="white",
                  font=("Arial", 10, "bold"), width=18, command=self.cerrar_sesion).pack(pady=5)

    def cambiar_contrasena(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Cambiar Contrasena")
        ventana.geometry("350x200")
        ventana.configure(bg="#e8f0fe")

        tk.Label(ventana, text="Contrasena actual:", bg="#e8f0fe").place(x=20, y=20)
        entry_actual = tk.Entry(ventana, show="*", width=25)
        entry_actual.place(x=150, y=20)

        tk.Label(ventana, text="Nueva contrasena:", bg="#e8f0fe").place(x=20, y=60)
        entry_nueva = tk.Entry(ventana, show="*", width=25)
        entry_nueva.place(x=150, y=60)

        tk.Label(ventana, text="Confirmar:", bg="#e8f0fe").place(x=20, y=100)
        entry_confirmar = tk.Entry(ventana, show="*", width=25)
        entry_confirmar.place(x=150, y=100)

        def guardar_cambio():
            actual = entry_actual.get()
            nueva = entry_nueva.get()
            confirmar = entry_confirmar.get()

            if hash_contrasena(actual) != self.usuarios[self.usuario_actual]["contrasena"]:
                messagebox.showerror("Error", "Contrasena actual incorrecta")
                return
            if nueva != confirmar:
                messagebox.showerror("Error", "Las contrasenas no coinciden")
                return
            valida, msg = validar_contrasena(nueva)
            if not valida:
                messagebox.showerror("Error", f"Contrasena debil: {msg}")
                return

            self.usuarios[self.usuario_actual]["contrasena"] = hash_contrasena(nueva)
            guardar_usuarios(self.usuarios)
            messagebox.showinfo("Exito", "Contrasena actualizada")
            ventana.destroy()

        tk.Button(ventana, text="Guardar", bg="#4CAF50", fg="white", command=guardar_cambio).place(x=80, y=140)
        tk.Button(ventana, text="Cancelar", bg="#757575", fg="white", command=ventana.destroy).place(x=190, y=140)

    def ver_usuarios(self):
        if not self.usuarios:
            messagebox.showinfo("Usuarios", "No hay usuarios registrados")
            return

        ventana = tk.Toplevel(self.root)
        ventana.title("Lista de Usuarios")
        ventana.geometry("500x300")
        ventana.configure(bg="#e8f0fe")

        columnas = ("Usuario", "Nombre", "Email", "Registro")
        tree = __import__("tkinter").ttk.Treeview(ventana, columns=columnas, show="headings", height=10)

        for col in columnas:
            tree.heading(col, text=col)
            tree.column(col, width=120)

        for usr, datos in self.usuarios.items():
            tree.insert("", "end", values=(usr, datos["nombre"], datos["email"], datos["fecha_registro"]))

        tree.pack(padx=10, pady=10, fill="both", expand=True)

    def cerrar_sesion(self):
        self.usuario_actual = None
        self.mostrar_login()

    def ejecutar(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = SistemaLogin()
    app.ejecutar()
