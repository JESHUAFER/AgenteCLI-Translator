import tkinter as tk
from tkinter import messagebox, ttk
import os
from agente_core import AgenteCLITranslator

RUTA_BASE = "base_conocimiento.json"
RUTA_HISTORIAL = "historial.txt"


class AgenteCLIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AgenteCLI-Translator")
        self.root.geometry("820x560")
        self.root.configure(bg="#1e1e1e")

        self.agente = AgenteCLITranslator(RUTA_BASE, RUTA_HISTORIAL)

        # Modo: Cisco -> MikroTik o viceversa
        self.modo_var = tk.StringVar(value="Cisco → MikroTik")

        self._crear_widgets()

    def _crear_widgets(self):
        # Título
        titulo = tk.Label(
            self.root,
            text="AgenteCLI-Translator",
            font=("Segoe UI", 18, "bold"),
            fg="#ffffff",
            bg="#1e1e1e",
        )
        titulo.pack(pady=8)

        # Frame superior: modo + entrada tipo CLI
        top_frame = tk.Frame(self.root, bg="#252526", bd=1, relief="solid")
        top_frame.pack(padx=10, pady=5, fill="x")

        # Selector de modo
        tk.Label(
            top_frame,
            text="Modo de traducción:",
            bg="#252526",
            fg="#ffffff",
            font=("Segoe UI", 10),
        ).pack(side="left", padx=8, pady=6)

        modo_cb = ttk.Combobox(
            top_frame,
            textvariable=self.modo_var,
            values=["Cisco → MikroTik", "MikroTik → Cisco"],
            state="readonly",
            width=22,
        )
        modo_cb.pack(side="left", padx=5)

        # Etiqueta tipo "CLI"
        tk.Label(
            top_frame,
            text="CLI>",
            bg="#252526",
            fg="#00ff00",
            font=("Consolas", 11, "bold"),
        ).pack(side="left", padx=(20, 2))

        # Entrada de comando
        self.entry_comando = tk.Entry(
            top_frame, font=("Consolas", 11), bg="#1e1e1e", fg="#ffffff", insertbackground="#ffffff", width=60
        )
        self.entry_comando.pack(side="left", padx=4, pady=6)
        self.entry_comando.focus()

        # Enlazar Enter y Tab como en un CLI real
        self.entry_comando.bind("<Return>", self._evento_enter)
        self.entry_comando.bind("<Tab>", self._evento_tab)

        # Botón Traducir (por si se quiere usar mouse)
        btn_traducir = tk.Button(
            top_frame,
            text="Traducir",
            command=self.traducir,
            bg="#0078d7",
            fg="#ffffff",
            font=("Segoe UI", 9),
            width=10,
        )
        btn_traducir.pack(side="left", padx=6)

        # Frame de botones de funciones
        btn_frame = tk.Frame(self.root, bg="#1e1e1e")
        btn_frame.pack(padx=10, pady=5, fill="x")

        tk.Button(
            btn_frame,
            text="Aprender nueva regla",
            command=self.aprender,
            bg="#28a745",
            fg="#ffffff",
            font=("Segoe UI", 9),
            width=20,
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Ver Base de Conocimiento",
            command=self.ver_base,
            bg="#17a2b8",
            fg="#ffffff",
            font=("Segoe UI", 9),
            width=24,
        ).pack(side="left", padx=5)

        tk.Button(
            btn_frame,
            text="Ver Historial",
            command=self.ver_historial,
            bg="#6c757d",
            fg="#ffffff",
            font=("Segoe UI", 9),
            width=16,
        ).pack(side="left", padx=5)

        # Área de salida estilo consola
        salida_frame = tk.Frame(self.root, bg="#1e1e1e")
        salida_frame.pack(padx=10, pady=(5, 10), fill="both", expand=True)

        tk.Label(
            salida_frame,
            text="Salida del agente:",
            bg="#1e1e1e",
            fg="#ffffff",
            font=("Segoe UI", 10),
        ).pack(anchor="w")

        self.text_salida = tk.Text(
            salida_frame,
            font=("Consolas", 10),
            bg="#1e1e1e",
            fg="#d4d4d4",
            insertbackground="#ffffff",
            wrap="word",
        )
        self.text_salida.pack(fill="both", expand=True)

    # ----------------- Eventos de teclado -----------------

    def _evento_enter(self, event):
        """Enter ejecuta la traducción como en un CLI."""
        self.traducir()
        return "break"

    def _evento_tab(self, event):
        """Tab hace autocompletado de comando."""
        self.autocompletar()
        return "break"

    # ----------------- Lógica de interfaz -----------------

    def escribir_salida(self, texto: str):
        self.text_salida.insert(tk.END, texto + "\n")
        self.text_salida.see(tk.END)

    def traducir(self):
        comando = self.entry_comando.get().strip()
        if not comando:
            messagebox.showwarning("Atención", "Ingresa un comando primero.")
            return

        modo = self.modo_var.get()
        self.escribir_salida(f"CLI> {comando}")

        if modo == "Cisco → MikroTik":
            regla = self.agente.traducir_desde_cisco(comando)
            if regla:
                texto = (
                    f"  Cisco   : {regla['cisco']}\n"
                    f"  MikroTik: {regla['mikrotik']}\n"
                    f"  Contexto: {regla['contexto']}\n"
                    f"  Confianza: {regla['confianza']}\n"
                    f"  Usos: {regla['usos']}\n"
                )
                self.escribir_salida(texto)
            else:
                self.escribir_salida(
                    "  No se encontró traducción Cisco → MikroTik para este comando."
                )
                self.escribir_salida(
                    "  Usa el botón 'Aprender nueva regla' para enseñarle al agente."
                )
        else:
            regla = self.agente.traducir_desde_mikrotik(comando)
            if regla:
                texto = (
                    f"  MikroTik: {regla['mikrotik']}\n"
                    f"  Cisco   : {regla['cisco']}\n"
                    f"  Contexto: {regla['contexto']}\n"
                    f"  Confianza: {regla['confianza']}\n"
                    f"  Usos: {regla['usos']}\n"
                )
                self.escribir_salida(texto)
            else:
                self.escribir_salida(
                    "  No se encontró traducción MikroTik → Cisco para este comando."
                )
                self.escribir_salida(
                    "  Usa el botón 'Aprender nueva regla' para enseñarle al agente."
                )

        self.entry_comando.select_range(0, tk.END)

    def autocompletar(self):
        """Autocompletado de comandos con limpieza dinámica."""
        parcial = self.entry_comando.get().strip()
        modo = self.modo_var.get()

        if not parcial:
            return

        # Selecciona lista según el modo actual
        if modo == "Cisco → MikroTik":
            lista = self.agente.base.listar_cisco()
        else:
            lista = self.agente.base.listar_mikrotik()

        # Filtra las coincidencias que inician con el texto parcial
        coincidencias = [cmd for cmd in lista if cmd.lower().startswith(parcial.lower())]

        # Limpia coincidencias anteriores
        self._limpiar_coincidencias_previas()

        if not coincidencias:
            self.escribir_salida("  Sin coincidencias para autocompletar.")
            return

        # Si hay una sola coincidencia: completa todo
        if len(coincidencias) == 1:
            self.entry_comando.delete(0, tk.END)
            self.entry_comando.insert(0, coincidencias[0])
            return

        # Calcula prefijo común
        def prefijo_comun(strings):
            if not strings:
                return ""
            s1 = min(strings).lower()
            s2 = max(strings).lower()
            i = 0
            while i < len(s1) and i < len(s2) and s1[i] == s2[i]:
                i += 1
            return s1[:i]

        prefijo = prefijo_comun(coincidencias)

        # Si puede avanzar parcialmente
        if len(prefijo) > len(parcial):
            primera = coincidencias[0]
            nuevo_texto = primera[:len(prefijo)]
            self.entry_comando.delete(0, tk.END)
            self.entry_comando.insert(0, nuevo_texto)
        else:
            self.escribir_salida("  Coincidencias posibles:")

        # Mostrar lista de coincidencias actualizadas
        for c in coincidencias[:10]:
            self.escribir_salida(f"   - {c}")

        # Guarda coincidencias para limpiar la próxima vez
        self._ultimas_coincidencias = coincidencias

    def _limpiar_coincidencias_previas(self):
        """Elimina del área de salida las coincidencias anteriores."""
        try:
            contenido = self.text_salida.get("1.0", tk.END).splitlines()
            nuevo = []
            for linea in contenido:
                if (
                    linea.strip().startswith("- ")
                    or linea.strip().startswith("Coincidencias posibles")
                    or linea.strip().startswith("Sin coincidencias")
                ):
                    continue
                nuevo.append(linea)
            self.text_salida.delete("1.0", tk.END)
            self.text_salida.insert("1.0", "\n".join(nuevo).strip() + "\n")
        except Exception:
            pass


    def aprender(self):
        """Ventana para aprendizaje supervisado desde la GUI."""
        comando_actual = self.entry_comando.get().strip()
        if not comando_actual:
            messagebox.showwarning(
                "Atención", "Ingresa un comando en la línea CLI antes de aprender."
            )
            return

        modo = self.modo_var.get()

        ventana = tk.Toplevel(self.root)
        ventana.title("Nuevo conocimiento")
        ventana.geometry("460x260")
        ventana.configure(bg="#ffffff")

        if modo == "Cisco → MikroTik":
            txt_origen = "Comando Cisco (origen):"
            txt_destino = "Comando MikroTik equivalente:"
            valor_origen = comando_actual
        else:
            txt_origen = "Comando MikroTik (origen):"
            txt_destino = "Comando Cisco equivalente:"
            valor_origen = comando_actual

        tk.Label(ventana, text=txt_origen, bg="#ffffff").pack(pady=(10, 2))
        entrada_origen = tk.Entry(ventana, font=("Consolas", 10), width=60)
        entrada_origen.pack()
        entrada_origen.insert(0, valor_origen)

        tk.Label(ventana, text=txt_destino, bg="#ffffff").pack(pady=(10, 2))
        entrada_destino = tk.Entry(ventana, font=("Consolas", 10), width=60)
        entrada_destino.pack()

        tk.Label(ventana, text="Contexto (opcional):", bg="#ffffff").pack(pady=(10, 2))
        entrada_contexto = tk.Entry(ventana, font=("Segoe UI", 10), width=40)
        entrada_contexto.pack()

        def guardar():
            origen = entrada_origen.get().strip()
            destino = entrada_destino.get().strip()
            contexto = entrada_contexto.get().strip() or "desconocido"

            if not origen or not destino:
                messagebox.showwarning(
                    "Atención", "Debes completar los comandos de origen y destino."
                )
                return

            if modo == "Cisco → MikroTik":
                cisco = origen
                mikrotik = destino
            else:
                cisco = destino
                mikrotik = origen

            nueva = self.agente.aprender(cisco, mikrotik, contexto)
            messagebox.showinfo(
                "Aprendizaje",
                f"Regla agregada:\nCisco: {nueva['cisco']}\nMikroTik: {nueva['mikrotik']}",
            )
            ventana.destroy()

        tk.Button(
            ventana,
            text="Guardar",
            command=guardar,
            bg="#28a745",
            fg="#ffffff",
            width=14,
        ).pack(pady=15)

    def ver_base(self):
        ventana = tk.Toplevel(self.root)
        ventana.title("Base de conocimiento")
        ventana.geometry("760x420")
        ventana.configure(bg="#f2f2f2")

        cols = ("Cisco", "MikroTik", "Contexto", "Confianza", "Usos")
        tree = ttk.Treeview(ventana, columns=cols, show="headings")
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, width=150, anchor="w")
        tree.pack(fill="both", expand=True)

        for r in self.agente.base.reglas:
            tree.insert(
                "",
                "end",
                values=(
                    r.get("cisco", ""),
                    r.get("mikrotik", ""),
                    r.get("contexto", ""),
                    r.get("confianza", 0),
                    r.get("usos", 0),
                ),
            )

    def ver_historial(self):
        if not os.path.exists(RUTA_HISTORIAL):
            messagebox.showinfo("Historial", "No hay registros todavía.")
            return

        ventana = tk.Toplevel(self.root)
        ventana.title("Historial de actividad")
        ventana.geometry("680x420")
        ventana.configure(bg="#ffffff")

        text = tk.Text(ventana, wrap="word", font=("Consolas", 10))
        text.pack(fill="both", expand=True)

        with open(RUTA_HISTORIAL, "r", encoding="utf-8") as f:
            contenido = f.read()

        text.insert(tk.END, contenido)


if __name__ == "__main__":
    root = tk.Tk()
    app = AgenteCLIApp(root)
    root.mainloop()
