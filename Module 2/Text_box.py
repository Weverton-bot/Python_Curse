import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class GH180CapacitorTestUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Perfect Harmony GH180 Capacitor Test Software")
        self.root.geometry("1600x900")
        self.root.configure(bg="#efefef")
        self.root.minsize(1400, 800)

        self._build_header()
        self._build_main()
        self._build_bottom_table()

    def _build_header(self):
        header = tk.Frame(self.root, bg="#f5f5f5", height=70, relief="solid", bd=1)
        header.pack(side="top", fill="x")
        header.pack_propagate(False)

        logo = tk.Label(
            header,
            text="INNOMOTICS",
            bg="#d6ea00",
            fg="black",
            font=("Arial", 20, "bold"),
            width=14
        )
        logo.pack(side="left", fill="y")

        title = tk.Label(
            header,
            text="Perfect Harmony GH180 Capacitor Test Software",
            bg="#f5f5f5",
            fg="black",
            font=("Arial", 24)
        )
        title.pack(side="left", expand=True)

        version = tk.Label(
            header,
            text="Innomotics Brazil Customer Service - Software Version 1.81",
            bg="#f5f5f5",
            fg="black",
            font=("Arial", 12)
        )
        version.pack(side="right", padx=20)

    def _build_main(self):
        main = tk.Frame(self.root, bg="#efefef")
        main.pack(fill="both", expand=True, padx=10, pady=10)

        self._build_left_panel(main)
        self._build_center_graph(main)
        self._build_right_panel(main)

    def _build_left_panel(self, parent):
        left = tk.Frame(parent, bg="#efefef", width=130)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        com_frame = tk.Frame(left, bg="#ffffff", relief="solid", bd=1)
        com_frame.pack(fill="x", pady=(0, 10))

        tk.Label(com_frame, text="COM Port", font=("Arial", 12, "bold"), bg="white").pack(pady=(8, 0))
        self.com_var = tk.StringVar(value="7")
        self.com_entry = tk.Entry(
            com_frame,
            textvariable=self.com_var,
            justify="center",
            font=("Arial", 18, "bold"),
            relief="flat",
            bg="white"
        )
        self.com_entry.pack(fill="x", padx=10, pady=(5, 10))

        self.btn_detect = tk.Button(left, text="Detectar Portas", font=("Arial", 12), height=2, command=self.detect_ports)
        self.btn_detect.pack(fill="x", pady=4)

        self.btn_connect = tk.Button(left, text="Conectar", font=("Arial", 12), height=2, command=self.connect_port)
        self.btn_connect.pack(fill="x", pady=4)

        self.btn_pause = tk.Button(left, text="Pausar", font=("Arial", 12), height=2, state="disabled", command=self.pause_test)
        self.btn_pause.pack(fill="x", pady=4)

        self.btn_start = tk.Button(left, text="Iniciar teste", font=("Arial", 12), height=2, state="disabled", command=self.start_test)
        self.btn_start.pack(fill="x", pady=4)

        self.btn_calc = tk.Button(left, text="Calcular", font=("Arial", 12), height=2, command=self.calculate)
        self.btn_calc.pack(fill="x", pady=4)

    def _build_center_graph(self, parent):
        center = tk.Frame(parent, bg="#efefef")
        center.pack(side="left", fill="both", expand=True, padx=(0, 10))

        graph_container = tk.Frame(center, bg="white", relief="solid", bd=1)
        graph_container.pack(fill="both", expand=True)

        self.figure = Figure(figsize=(8, 6), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_title("Scope", fontsize=14)
        self.ax.set_xlabel("Tempo (s)", fontsize=12)
        self.ax.set_ylabel("Tensão (V)", fontsize=12)
        self.ax.set_xlim(0, 10)
        self.ax.set_ylim(0, 1.0)
        self.ax.grid(True, linestyle="-", alpha=0.3)

        self.canvas_plot = FigureCanvasTkAgg(self.figure, master=graph_container)
        self.canvas_plot.draw()
        self.canvas_plot.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        graph_label = tk.Label(center, text="Área do Gráfico", bg="#efefef", fg="gray", font=("Arial", 10))
        graph_label.pack(anchor="e", pady=5)

    def _build_right_panel(self, parent):
        right = tk.Frame(parent, bg="#efefef", width=520)
        right.pack(side="left", fill="y")
        right.pack_propagate(False)

        values_frame = tk.Frame(right, bg="#efefef")
        values_frame.pack(fill="x", pady=(10, 5))

        tk.Label(values_frame, text="1/3", font=("Arial", 12, "bold"), width=10).grid(row=0, column=0)
        tk.Label(values_frame, text="2/3", font=("Arial", 12, "bold"), width=10).grid(row=0, column=1)
        tk.Label(values_frame, text="+", font=("Arial", 12, "bold"), width=10).grid(row=0, column=2)

        self.val_13 = tk.StringVar(value="0,531")
        self.val_23 = tk.StringVar(value="0,262")
        self.val_p = tk.StringVar(value="0,172")

        entry_style = {"font": ("Arial", 12), "justify": "center", "width": 10}

        tk.Entry(values_frame, textvariable=self.val_13, **entry_style).grid(row=1, column=0, padx=5)
        tk.Entry(values_frame, textvariable=self.val_23, **entry_style).grid(row=1, column=1, padx=5)
        tk.Entry(values_frame, textvariable=self.val_p, **entry_style).grid(row=1, column=2, padx=5)

        diagram_frame = tk.Frame(right, bg="white", relief="solid", bd=1)
        diagram_frame.pack(fill="both", expand=True, pady=(10, 10))

        self.diagram = tk.Canvas(diagram_frame, bg="white", highlightthickness=0)
        self.diagram.pack(fill="both", expand=True)
        self.diagram.bind("<Configure>", self._draw_diagram)

        bottom_select = tk.Frame(right, bg="#efefef")
        bottom_select.pack(fill="x")

        tk.Label(bottom_select, text="", bg="#efefef").pack(side="left", padx=5)

        self.model_var = tk.StringVar(value="Gen3 - 260A")
        combo = ttk.Combobox(
            bottom_select,
            textvariable=self.model_var,
            values=["Gen3 - 260A", "Gen3 - 300A", "Gen4 - 260A"],
            state="readonly",
            width=20
        )
        combo.pack(side="left", pady=5)

    def _build_bottom_table(self):
        bottom = tk.Frame(self.root, bg="#efefef")
        bottom.pack(fill="x", padx=10, pady=(0, 10))

        table_container = tk.Frame(bottom, bg="white", relief="solid", bd=1)
        table_container.pack(anchor="center")

        top_info = tk.Frame(table_container, bg="white")
        top_info.pack(fill="x")

        tk.Label(top_info, text="Gen3 - 260A", font=("Arial", 12, "bold"), bg="white", width=30).grid(row=0, column=0, padx=10, pady=5)
        tk.Label(top_info, text="S/N:", font=("Arial", 12, "bold"), bg="white", width=10).grid(row=0, column=1, padx=10, pady=5)

        nominal_frame = tk.Frame(table_container, bg="white")
        nominal_frame.pack(fill="x")

        tk.Label(
            nominal_frame,
            text="Capacitância Nominal (uF):",
            font=("Arial", 12, "bold"),
            bg="white"
        ).grid(row=0, column=0, padx=10, pady=5, sticky="w")

        self.nominal_cap = tk.StringVar(value="60000")
        tk.Entry(
            nominal_frame,
            textvariable=self.nominal_cap,
            font=("Arial", 12),
            justify="center",
            width=12
        ).grid(row=0, column=1, padx=10, pady=5)

        columns = ("dc_link", "dv", "dt", "cuf", "desvio")
        self.tree = ttk.Treeview(table_container, columns=columns, show="headings", height=4)

        self.tree.heading("dc_link", text="DC Link")
        self.tree.heading("dv", text="ΔV")
        self.tree.heading("dt", text="Δt")
        self.tree.heading("cuf", text="C (uF)")
        self.tree.heading("desvio", text="desvio (%)")

        self.tree.column("dc_link", width=100, anchor="center")
        self.tree.column("dv", width=100, anchor="center")
        self.tree.column("dt", width=100, anchor="center")
        self.tree.column("cuf", width=120, anchor="center")
        self.tree.column("desvio", width=120, anchor="center")

        self.tree.pack(padx=10, pady=10)

        dados_iniciais = [
            ("1/3", "3,051", "4,30", "27577", "-54,04%"),
            ("2/3", "3,055", "4,30", "27540", "-54,10%"),
            ("+",   "3,063", "4,30", "27466", "-54,22%"),
        ]

        for item in dados_iniciais:
            self.tree.insert("", "end", values=item)

    def _draw_diagram(self, event=None):
        c = self.diagram
        c.delete("all")

        w = c.winfo_width()
        h = c.winfo_height()

        # Barramentos
        c.create_line(80, 60, w - 80, 60, width=2, fill="red")
        c.create_line(80, h - 60, w - 80, h - 60, width=2, fill="black")

        # Sinal + e -
        c.create_text(w // 2, 40, text="+", font=("Arial", 14, "bold"))
        c.create_text(w // 2, h - 40, text="-", font=("Arial", 14, "bold"))

        # Entradas A1A, A1B, A1C
        y1 = h * 0.35
        y2 = h * 0.50
        y3 = h * 0.65

        for y, label in [(y1, "A1A"), (y2, "A1B"), (y3, "A1C")]:
            c.create_text(25, y, text=label, font=("Arial", 12))
            c.create_line(40, y, 120, y, width=2)

        # Blocos FA e FC
        c.create_rectangle(70, y1 - 12, 100, y1 + 12, width=2)
        c.create_text(85, y1, text="FA", font=("Arial", 10, "bold"))

        c.create_rectangle(70, y3 - 12, 100, y3 + 12, width=2)
        c.create_text(85, y3, text="FC", font=("Arial", 10, "bold"))

        # Retificador simplificado
        x_rect = 180
        diode_space = 70
        for i in range(3):
            x = x_rect + i * diode_space
            c.create_line(x, 60, x, h - 60, width=2)
            # superior
            c.create_polygon(x - 10, 95, x + 10, 95, x, 65, fill="black")
            c.create_line(x - 12, 95, x + 12, 95, width=2)
            # inferior
            c.create_polygon(x - 10, h - 95, x + 10, h - 95, x, h - 65, fill="black")
            c.create_line(x - 12, h - 95, x + 12, h - 95, width=2)

        # Capacitores / divisões 1/3, 2/3, +
        x_cap = w * 0.55
        c.create_line(x_cap, 60, x_cap, h - 60, width=2, fill="#444")

        # resistores/divisões
        c.create_text(x_cap - 40, h * 0.40, text="2/3", font=("Arial", 12))
        c.create_text(x_cap - 40, h * 0.60, text="1/3", font=("Arial", 12))

        # "capacitores" esquemáticos
        def draw_cap(x, y, color):
            c.create_line(x, y - 25, x, y - 5, width=2, fill=color)
            c.create_line(x - 18, y - 5, x + 18, y - 5, width=2, fill=color)
            c.create_line(x - 18, y + 5, x + 18, y + 5, width=2, fill=color)
            c.create_line(x, y + 5, x, y + 25, width=2, fill=color)

        draw_cap(x_cap + 60, h * 0.28, "red")
        draw_cap(x_cap + 60, h * 0.50, "green")
        draw_cap(x_cap + 60, h * 0.72, "blue")

        # pontos de medição coloridos
        c.create_line(x_cap - 60, h * 0.28, x_cap + 10, h * 0.28, width=2, fill="red")
        c.create_line(x_cap - 60, h * 0.50, x_cap + 10, h * 0.50, width=2, fill="green")
        c.create_line(x_cap - 60, h * 0.72, x_cap + 10, h * 0.72, width=2, fill="blue")

        # Ponte IGBT simplificada
        x_left = w * 0.72
        x_right = w * 0.86
        y_top = h * 0.35
        y_mid = h * 0.50
        y_bot = h * 0.65

        def draw_switch_pair(x, label_top, label_bot):
            c.create_line(x, 60, x, y_top - 20, width=2)
            c.create_rectangle(x - 18, y_top - 20, x + 18, y_top + 20, width=2)
            c.create_text(x, y_top, text=label_top, font=("Arial", 11))
            c.create_line(x, y_top + 20, x, y_mid, width=2)

            c.create_line(x, y_mid, x, y_bot - 20, width=2)
            c.create_rectangle(x - 18, y_bot - 20, x + 18, y_bot + 20, width=2)
            c.create_text(x, y_bot, text=label_bot, font=("Arial", 11))
            c.create_line(x, y_bot + 20, x, h - 60, width=2)

        draw_switch_pair(x_left, "Q1", "Q2")
        draw_switch_pair(x_right, "Q3", "Q4")

        # Saídas T1 e T2
        c.create_line(x_left, y_mid, w - 30, y_mid, width=2)
        c.create_line(x_right, y_top + 40, w - 30, y_top + 40, width=2)

        c.create_text(w - 10, y_mid, text="T1", anchor="w", font=("Arial", 12))
        c.create_text(w - 10, y_top + 40, text="T2", anchor="w", font=("Arial", 12))

    # =========================
    # FUNÇÕES PLACEHOLDER
    # =========================
    def detect_ports(self):
        print("Detectar portas")

    def connect_port(self):
        print(f"Conectar na COM {self.com_var.get()}")
        self.btn_start.config(state="normal")
        self.btn_pause.config(state="normal")

    def pause_test(self):
        print("Pausar teste")

    def start_test(self):
        print("Iniciar teste")

    def calculate(self):
        print("Calcular")

    # =========================
    # EXEMPLO DE ATUALIZAÇÃO DO GRÁFICO
    # =========================
    def update_plot(self, x_data, y_data):
        self.ax.clear()
        self.ax.set_title("Scope", fontsize=14)
        self.ax.set_xlabel("Tempo (s)", fontsize=12)
        self.ax.set_ylabel("Tensão (V)", fontsize=12)
        self.ax.set_xlim(min(x_data) if x_data else 0, max(x_data) if x_data else 10)
        self.ax.set_ylim(0, max(y_data) * 1.1 if y_data else 1.0)
        self.ax.grid(True, linestyle="-", alpha=0.3)
        self.ax.plot(x_data, y_data)
        self.canvas_plot.draw()


if __name__ == "__main__":
    root = tk.Tk()
    app = GH180CapacitorTestUI(root)
    root.mainloop()