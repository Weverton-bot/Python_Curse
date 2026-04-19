import math
import os
import platform
import random
import time
import tkinter as tk
from tkinter import ttk, messagebox

SERIAL_AVAILABLE = True
MATPLOTLIB_AVAILABLE = True

try:
    import serial
    import serial.tools.list_ports
except Exception:
    SERIAL_AVAILABLE = False

try:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
except Exception:
    MATPLOTLIB_AVAILABLE = False


class SerialManager:
    def __init__(self):
        self.ser = None
        self.is_open = False

    def get_os_name(self):
        return platform.system().lower()

    def list_ports_with_info(self):
        if not SERIAL_AVAILABLE:
            return []

        ports = serial.tools.list_ports.comports()
        result = []

        for p in ports:
            item = {
                "device": p.device,
                "description": p.description or "",
                "hwid": p.hwid or "",
            }
            result.append(item)

        return result

    def list_ports(self):
        """
        Retorna portas ordenadas por prioridade.
        Linux:
            prioriza /dev/ttyUSB* e /dev/ttyACM*
            deixa ttyS* por último
        Windows:
            prioriza COMs USB/serial pela descrição
        """
        ports_info = self.list_ports_with_info()
        os_name = self.get_os_name()

        def linux_priority(item):
            dev = item["device"]
            desc = item["description"].lower()

            if "/dev/ttyusb" in dev.lower():
                return (0, dev)
            if "/dev/ttyacm" in dev.lower():
                return (1, dev)
            if "usb" in desc:
                return (2, dev)
            if "/dev/ttyama" in dev.lower():
                return (3, dev)
            if "/dev/ttys" in dev.lower():
                return (9, dev)
            return (5, dev)

        def windows_priority(item):
            desc = item["description"].lower()
            dev = item["device"].lower()

            if "usb" in desc:
                return (0, dev)
            if "serial" in desc:
                return (1, dev)
            if dev.startswith("com"):
                return (2, dev)
            return (5, dev)

        if os_name == "linux":
            ordered = sorted(ports_info, key=linux_priority)
        elif os_name == "windows":
            ordered = sorted(ports_info, key=windows_priority)
        else:
            ordered = ports_info

        return [p["device"] for p in ordered]

    def get_preferred_port(self):
        ports_info = self.list_ports_with_info()
        os_name = self.get_os_name()

        if not ports_info:
            return None

        if os_name == "linux":
            for p in ports_info:
                dev = p["device"].lower()
                if "/dev/ttyusb" in dev:
                    return p["device"]
            for p in ports_info:
                dev = p["device"].lower()
                if "/dev/ttyacm" in dev:
                    return p["device"]
            for p in ports_info:
                dev = p["device"].lower()
                if "/dev/ttyama" in dev:
                    return p["device"]
            return self.list_ports()[0]

        if os_name == "windows":
            ordered = self.list_ports()
            return ordered[0] if ordered else None

        ordered = self.list_ports()
        return ordered[0] if ordered else None

    def open(self, port, baudrate=115200, bytesize=8, parity="N", stopbits=1, timeout=0.05):
        if not SERIAL_AVAILABLE:
            raise RuntimeError("pyserial não instalado.")

        parity_map = {
            "N": serial.PARITY_NONE,
            "E": serial.PARITY_EVEN,
            "O": serial.PARITY_ODD,
            "M": serial.PARITY_MARK,
            "S": serial.PARITY_SPACE,
        }

        stopbits_map = {
            1: serial.STOPBITS_ONE,
            1.5: serial.STOPBITS_ONE_POINT_FIVE,
            2: serial.STOPBITS_TWO,
        }

        try:
            self.ser = serial.Serial(
                port=port,
                baudrate=baudrate,
                bytesize=bytesize,
                parity=parity_map.get(parity, serial.PARITY_NONE),
                stopbits=stopbits_map.get(stopbits, serial.STOPBITS_ONE),
                timeout=timeout,
            )
        except PermissionError:
            if self.get_os_name() == "linux":
                raise PermissionError(
                    f"Sem permissão para abrir {port}.\n"
                    f"No Linux, adicione seu usuário ao grupo dialout:\n"
                    f"sudo usermod -aG dialout $USER\n"
                    f"Depois faça logout/login."
                )
            raise
        except Exception as e:
            raise RuntimeError(f"Falha ao abrir porta {port}: {e}")

        self.is_open = True

        try:
            self.ser.reset_input_buffer()
            self.ser.reset_output_buffer()
        except Exception:
            pass

    def close(self):
        if self.ser:
            try:
                self.ser.close()
            except Exception:
                pass
        self.ser = None
        self.is_open = False

    def write(self, text):
        if self.is_open and self.ser:
            self.ser.write(str(text).encode("utf-8", errors="ignore"))

    def read_available(self):
        if not self.is_open or not self.ser:
            return ""

        try:
            waiting = self.ser.in_waiting
            if waiting <= 0:
                return ""
            data = self.ser.read(waiting)
            return data.decode("utf-8", errors="ignore")
        except Exception:
            return ""


class GH180App:
    def __init__(self, root):
        self.root = root
        self.root.title("Perfect Harmony GH180 Capacitor Test Software")
        self.root.geometry("1850x920")
        self.root.configure(bg="#efefef")
        self.root.minsize(1550, 860)

        self.serial_manager = SerialManager()

        self.connected = False
        self.polling = False
        self.test_running = False
        self.simulation_mode = True

        self.start_time = None
        self.plot_x = []
        self.plot_y = []

        self.cell_models = {
            "Gen3 - 260A": {"test_current_a": 260.0, "nominal_cap_uF": 60000.0, "dt_default": 4.30},
            "Gen3 - 300A": {"test_current_a": 300.0, "nominal_cap_uF": 60000.0, "dt_default": 4.30},
            "Gen4 - 260A": {"test_current_a": 260.0, "nominal_cap_uF": 62000.0, "dt_default": 4.30},
            "Gen4 - 300A": {"test_current_a": 300.0, "nominal_cap_uF": 62000.0, "dt_default": 4.30},
        }

        self.bank_results = {
            "1/3": {"dv": 0.0, "dt": 0.0, "cuf": 0.0, "dev": 0.0},
            "2/3": {"dv": 0.0, "dt": 0.0, "cuf": 0.0, "dev": 0.0},
            "+": {"dv": 0.0, "dt": 0.0, "cuf": 0.0, "dev": 0.0},
        }

        default_port = "COM7" if platform.system().lower() == "windows" else "/dev/ttyUSB0"

        self.com_var = tk.StringVar(value=default_port)
        self.serial_cfg_var = tk.StringVar(value="115200,N,8,1")
        self.status_var = tk.StringVar(value="Desconectado")

        self.cell_var = tk.StringVar(value="Gen3 - 260A")
        self.sn_var = tk.StringVar(value="")
        self.nominal_cap_var = tk.StringVar(value="60000")

        self.val_13_var = tk.StringVar(value="3,051")
        self.val_23_var = tk.StringVar(value="3,055")
        self.val_p_var = tk.StringVar(value="3,063")

        self.log_var = tk.StringVar(value="Sistema pronto.")
        self.graph_channel_var = tk.StringVar(value="+")

        self.btn_connect = None
        self.btn_start = None
        self.btn_pause = None
        self.combo_ports = None
        self.combo_cell = None
        self.tree = None
        self.diagram = None

        self.figure = None
        self.ax = None
        self.canvas_plot = None

        self._build_ui()
        self.apply_cell_model()
        self.root.after(200, self.detect_ports)

    def _build_ui(self):
        self._build_header()

        main = tk.Frame(self.root, bg="#efefef")
        main.pack(fill="both", expand=True)

        self.left_panel = tk.Frame(main, bg="#efefef", width=120)
        self.left_panel.pack(side="left", fill="y")
        self.left_panel.pack_propagate(False)

        self.center_panel = tk.Frame(main, bg="#efefef")
        self.center_panel.pack(side="left", fill="both", expand=True, padx=(8, 8), pady=(8, 8))

        self.right_panel = tk.Frame(main, bg="#efefef", width=560)
        self.right_panel.pack(side="left", fill="y", padx=(0, 8), pady=(8, 8))
        self.right_panel.pack_propagate(False)

        self._build_left_panel()
        self._build_center_panel()
        self._build_right_panel()
        self._build_bottom_result_table()

    def _build_header(self):
        header = tk.Frame(self.root, bg="#f7f7f7", height=58, relief="solid", bd=1)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header, text="INNOMOTICS", bg="#d7ef00", fg="black",
            font=("Arial", 20, "bold"), width=12
        ).pack(side="left", fill="y")

        tk.Label(
            header, text="Perfect Harmony GH180 Capacitor Test Software",
            bg="#f7f7f7", fg="black", font=("Arial", 28)
        ).pack(side="left", expand=True)

        tk.Label(
            header,
            text="Innomotics Brazil Customer Service - Software Version 1.81",
            bg="#f7f7f7", fg="black", font=("Arial", 11)
        ).pack(side="right", padx=20)

    def _build_left_panel(self):
        top_box = tk.Frame(self.left_panel, bg="white", relief="solid", bd=1)
        top_box.pack(fill="x", pady=(0, 8))

        tk.Label(top_box, text="COM Port", bg="white", font=("Arial", 15, "bold")).pack(pady=(8, 2))

        self.combo_ports = ttk.Combobox(
            top_box, textvariable=self.com_var, values=[],
            width=10, justify="center", state="normal"
        )
        self.combo_ports.pack(pady=(2, 4), padx=6)

        tk.Label(top_box, textvariable=self.status_var, bg="white", fg="gray30", font=("Arial", 10)).pack(pady=(0, 8))

        self._left_button("Detectar Portas", self.detect_ports)
        self.btn_connect = self._left_button("Conectar", self.toggle_connection)
        self.btn_pause = self._left_button("Pausar", self.pause_test, state="disabled")
        self.btn_start = self._left_button("Iniciar teste", self.start_test, state="disabled")
        self._left_button("Calcular", self.calculate_all_banks)

        tk.Label(self.left_panel, text="Serial", bg="#efefef", font=("Arial", 11, "bold")).pack(anchor="w", pady=(12, 4))
        tk.Entry(self.left_panel, textvariable=self.serial_cfg_var, justify="center", font=("Arial", 11)).pack(fill="x")

    def _left_button(self, text, command, state="normal"):
        btn = tk.Button(
            self.left_panel, text=text, command=command, state=state,
            font=("Arial", 12), bg="#f3f3f3", relief="raised", bd=1, height=2
        )
        btn.pack(fill="x", pady=4)
        return btn

    def _build_center_panel(self):
        graph_frame = tk.Frame(self.center_panel, bg="white", relief="solid", bd=1)
        graph_frame.pack(fill="both", expand=True)

        top_bar = tk.Frame(graph_frame, bg="white")
        top_bar.pack(fill="x", padx=8, pady=(8, 0))

        tk.Label(top_bar, text="Canal:", bg="white", font=("Arial", 11)).pack(side="left")
        for ch in ("1/3", "2/3", "+"):
            ttk.Radiobutton(
                top_bar, text=ch, value=ch,
                variable=self.graph_channel_var, command=self.redraw_plot
            ).pack(side="left", padx=6)

        if MATPLOTLIB_AVAILABLE:
            self.figure = Figure(figsize=(10, 6), dpi=100)
            self.ax = self.figure.add_subplot(111)
            self._configure_axes()

            self.canvas_plot = FigureCanvasTkAgg(self.figure, graph_frame)
            self.canvas_plot.draw()
            self.canvas_plot.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)
        else:
            fallback = tk.Canvas(graph_frame, bg="white")
            fallback.pack(fill="both", expand=True)
            fallback.create_text(500, 250, text="Matplotlib não disponível", font=("Arial", 18), fill="gray")

        tk.Label(self.center_panel, textvariable=self.log_var, bg="#efefef", fg="gray20", font=("Arial", 10)).pack(anchor="w", pady=(4, 0))

    def _build_right_panel(self):
        values_box = tk.Frame(self.right_panel, bg="#efefef")
        values_box.pack(fill="x", pady=(40, 8))

        headers = ["1/3", "2/3", "+"]
        vars_list = [self.val_13_var, self.val_23_var, self.val_p_var]
        colors = ["#0066cc", "#00aa44", "#ff0000"]

        for i, h in enumerate(headers):
            tk.Label(values_box, text=h, bg="#efefef", font=("Arial", 12, "bold"), width=8).grid(row=0, column=i)

        for i, v in enumerate(vars_list):
            tk.Entry(
                values_box, textvariable=v, font=("Arial", 12), width=8,
                justify="center", relief="flat", bg="white"
            ).grid(row=1, column=i, padx=2, pady=(2, 0))

            line = tk.Canvas(values_box, width=72, height=3, bg="#efefef", highlightthickness=0)
            line.grid(row=2, column=i, pady=(0, 6))
            line.create_line(0, 1, 72, 1, width=3, fill=colors[i])

        diagram_box = tk.Frame(self.right_panel, bg="white", relief="solid", bd=1)
        diagram_box.pack(fill="both", expand=True)

        self.diagram = tk.Canvas(diagram_box, bg="white", highlightthickness=0)
        self.diagram.pack(fill="both", expand=True)
        self.diagram.bind("<Configure>", self._draw_diagram)

        cell_select_frame = tk.Frame(self.right_panel, bg="#efefef")
        cell_select_frame.pack(fill="x", pady=(8, 0))

        self.combo_cell = ttk.Combobox(
            cell_select_frame,
            textvariable=self.cell_var,
            values=list(self.cell_models.keys()),
            state="readonly",
            width=22,
            justify="center"
        )
        self.combo_cell.pack(anchor="center")
        self.combo_cell.bind("<<ComboboxSelected>>", lambda e: self.apply_cell_model())

    def _build_bottom_result_table(self):
        bottom = tk.Frame(self.center_panel, bg="#efefef")
        bottom.pack(fill="x", pady=(10, 0))

        container = tk.Frame(bottom, bg="white", relief="solid", bd=1)
        container.pack(anchor="center")

        top_row = tk.Frame(container, bg="white")
        top_row.pack(fill="x")

        tk.Label(top_row, textvariable=self.cell_var, bg="white", font=("Arial", 12, "bold"), width=24).grid(row=0, column=0, padx=8, pady=4)
        tk.Label(top_row, text="S/N:", bg="white", font=("Arial", 12, "bold"), width=8).grid(row=0, column=1, padx=(10, 0))
        tk.Entry(top_row, textvariable=self.sn_var, width=16, justify="center", font=("Arial", 11)).grid(row=0, column=2, padx=8)

        nominal_row = tk.Frame(container, bg="white")
        nominal_row.pack(fill="x")

        tk.Label(nominal_row, text="Capacitância Nominal (uF):", bg="white", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=8, pady=4)
        tk.Entry(nominal_row, textvariable=self.nominal_cap_var, width=12, justify="center", font=("Arial", 11)).grid(row=0, column=1, padx=8)

        columns = ("dc_link", "dv", "dt", "cuf", "desvio")
        self.tree = ttk.Treeview(container, columns=columns, show="headings", height=3)

        self.tree.heading("dc_link", text="DC Link")
        self.tree.heading("dv", text="ΔV")
        self.tree.heading("dt", text="Δt")
        self.tree.heading("cuf", text="C (uF)")
        self.tree.heading("desvio", text="desvio (%)")

        self.tree.column("dc_link", width=90, anchor="center")
        self.tree.column("dv", width=90, anchor="center")
        self.tree.column("dt", width=90, anchor="center")
        self.tree.column("cuf", width=110, anchor="center")
        self.tree.column("desvio", width=110, anchor="center")

        self.tree.pack(padx=8, pady=8)
        self.refresh_table()

    def _configure_axes(self):
        if not self.ax:
            return
        self.ax.clear()
        self.ax.set_title("Scope", fontsize=18)
        self.ax.set_xlabel("Tempo (s)", fontsize=12)
        self.ax.set_ylabel("Tensão (V)", fontsize=12)
        self.ax.set_xlim(0, 10)
        self.ax.set_ylim(0, 1.0)
        self.ax.grid(True, alpha=0.3)

    def redraw_plot(self):
        if not MATPLOTLIB_AVAILABLE or not self.ax:
            return

        self._configure_axes()

        if self.plot_x and self.plot_y:
            color = {"1/3": "blue", "2/3": "green", "+": "red"}[self.graph_channel_var.get()]
            self.ax.plot(self.plot_x, self.plot_y, linewidth=2, color=color)
            self.ax.set_xlim(max(0, self.plot_x[-1] - 10), max(10, self.plot_x[-1]))

            ymax = max(self.plot_y) * 1.1 if self.plot_y else 1.0
            ymin = min(self.plot_y) * 0.98 if self.plot_y else 0.0
            if ymax <= ymin:
                ymax = ymin + 1

            self.ax.set_ylim(ymin, ymax)

        self.canvas_plot.draw()

    def append_plot(self, value):
        if self.start_time is None:
            self.start_time = time.perf_counter()

        x = time.perf_counter() - self.start_time
        self.plot_x.append(x)
        self.plot_y.append(value)

        if len(self.plot_x) > 250:
            self.plot_x = self.plot_x[-250:]
            self.plot_y = self.plot_y[-250:]

        self.redraw_plot()

    def _draw_diagram(self, event=None):
        c = self.diagram
        c.delete("all")
        w = c.winfo_width()
        h = c.winfo_height()
        if w < 200 or h < 200:
            return

        c.create_line(80, 50, w - 80, 50, width=2, fill="red")
        c.create_line(80, h - 50, w - 80, h - 50, width=2, fill="black")

        c.create_text(w // 2, 35, text="+", font=("Arial", 14, "bold"))
        c.create_text(w // 2, h - 35, text="-", font=("Arial", 14, "bold"))

    def detect_ports(self):
        if not SERIAL_AVAILABLE:
            self.status_var.set("pyserial ausente")
            self.log("pyserial não instalado.")
            return

        ports = self.serial_manager.list_ports()
        self.combo_ports["values"] = ports

        preferred = self.serial_manager.get_preferred_port()
        if preferred:
            self.com_var.set(preferred)

        if ports:
            self.status_var.set("Portas detectadas")
            self.log("Portas encontradas: " + ", ".join(ports))
        else:
            self.status_var.set("Nenhuma porta")
            self.log("Nenhuma porta serial encontrada.")

    def parse_serial_cfg(self):
        parts = [p.strip() for p in self.serial_cfg_var.get().split(",")]
        if len(parts) != 4:
            raise ValueError("Formato serial inválido. Use 115200,N,8,1")

        baud = int(parts[0])
        parity = parts[1].upper()
        databits = int(parts[2])
        stopbits = float(parts[3]) if "." in parts[3] else int(parts[3])
        return baud, parity, databits, stopbits

    def toggle_connection(self):
        if self.connected:
            self.disconnect()
        else:
            self.connect()

    def connect(self):
        if not SERIAL_AVAILABLE:
            messagebox.showerror("Erro", "pyserial não instalado.")
            return

        port = self.com_var.get().strip()
        if not port:
            messagebox.showwarning("Aviso", "Selecione a porta.")
            return

        try:
            baud, parity, databits, stopbits = self.parse_serial_cfg()
            self.serial_manager.open(port, baud, databits, parity, stopbits)
            self.connected = True
            self.status_var.set(f"Conectado em {port}")
            self.btn_connect.config(text="Desconectar")
            self.btn_start.config(state="normal")
            self.btn_pause.config(state="normal")
            self.start_polling()
            self.log(f"Conectado em {port}")
        except Exception as e:
            messagebox.showerror("Erro de conexão", str(e))
            self.log(f"Falha de conexão: {e}")

    def disconnect(self):
        self.stop_polling()
        self.serial_manager.close()
        self.connected = False
        self.test_running = False
        self.status_var.set("Desconectado")
        self.btn_connect.config(text="Conectar")
        self.btn_start.config(state="disabled")
        self.btn_pause.config(state="disabled")
        self.log("Desconectado.")

    def start_polling(self):
        if self.polling:
            return
        self.polling = True
        self._poll()

    def stop_polling(self):
        self.polling = False

    def _poll(self):
        if not self.polling:
            return

        if self.connected:
            data = self.serial_manager.read_available()
            if data:
                self.on_serial_data(data)

        self.root.after(30, self._poll)

    def on_serial_data(self, data):
        parsed = self.try_parse_measurement_line(data)
        if not parsed:
            return

        if "1/3" in parsed:
            self.val_13_var.set(self.fmt_num(parsed["1/3"], 3))
        if "2/3" in parsed:
            self.val_23_var.set(self.fmt_num(parsed["2/3"], 3))
        if "+" in parsed:
            self.val_p_var.set(self.fmt_num(parsed["+"], 3))

        ch = self.graph_channel_var.get()
        if ch in parsed:
            self.append_plot(parsed[ch])

    def try_parse_measurement_line(self, text):
        result = {}
        for part in text.strip().split(";"):
            if "=" not in part:
                continue
            k, v = part.split("=", 1)
            k = k.strip()
            v = v.strip().replace(",", ".")
            if k in ("1/3", "2/3", "+"):
                try:
                    result[k] = float(v)
                except Exception:
                    pass
        return result if result else None

    def apply_cell_model(self):
        cell = self.cell_models[self.cell_var.get()]
        self.nominal_cap_var.set(str(int(cell["nominal_cap_uF"])))
        self.log(f"Célula selecionada: {self.cell_var.get()}")
        self.refresh_table()

    def start_test(self):
        self.test_running = True
        self.start_time = time.perf_counter()
        self.plot_x = []
        self.plot_y = []
        self.redraw_plot()
        self.log("Teste iniciado.")
        if self.simulation_mode:
            self._simulate()

    def pause_test(self):
        self.test_running = False
        self.log("Teste pausado.")

    def _simulate(self):
        if not self.test_running:
            return

        t = time.perf_counter() - self.start_time

        v13 = 3.051 + 0.01 * math.sin(2 * math.pi * 0.5 * t) + random.uniform(-0.002, 0.002)
        v23 = 3.055 + 0.01 * math.sin(2 * math.pi * 0.6 * t + 0.6) + random.uniform(-0.002, 0.002)
        vp = 3.063 + 0.01 * math.sin(2 * math.pi * 0.7 * t + 1.1) + random.uniform(-0.002, 0.002)

        self.val_13_var.set(self.fmt_num(v13, 3))
        self.val_23_var.set(self.fmt_num(v23, 3))
        self.val_p_var.set(self.fmt_num(vp, 3))

        selected = self.graph_channel_var.get()
        selected_value = {"1/3": v13, "2/3": v23, "+": vp}[selected]
        self.append_plot(selected_value)

        self.root.after(100, self._simulate)

    def calculate_all_banks(self):
        try:
            nominal = float(self.nominal_cap_var.get().replace(",", "."))
            cell = self.cell_models[self.cell_var.get()]
            current = cell["test_current_a"]
            dt = cell["dt_default"]

            values = {
                "1/3": float(self.val_13_var.get().replace(",", ".")),
                "2/3": float(self.val_23_var.get().replace(",", ".")),
                "+": float(self.val_p_var.get().replace(",", ".")),
            }

            for bank, dv in values.items():
                dv_safe = max(dv, 0.001)
                c_f = (current * dt) / dv_safe
                c_uF = c_f * 1_000_000.0
                dev = ((c_uF - nominal) / nominal) * 100.0

                self.bank_results[bank]["dv"] = dv
                self.bank_results[bank]["dt"] = dt
                self.bank_results[bank]["cuf"] = c_uF
                self.bank_results[bank]["dev"] = dev

            self.refresh_table()
            self.log("Cálculo dos 3 bancos concluído.")

        except Exception as e:
            messagebox.showerror("Erro", f"Falha no cálculo:\n{e}")

    def refresh_table(self):
        if not self.tree:
            return

        for item in self.tree.get_children():
            self.tree.delete(item)

        for bank in ("1/3", "2/3", "+"):
            r = self.bank_results[bank]
            self.tree.insert(
                "", "end",
                values=(
                    bank,
                    self.fmt_num(r["dv"], 3),
                    self.fmt_num(r["dt"], 2),
                    self.fmt_int(r["cuf"]),
                    self.fmt_percent(r["dev"]),
                )
            )

    def log(self, text):
        self.log_var.set(text)
        print(text)

    def fmt_num(self, val, digits=3):
        return f"{val:.{digits}f}".replace(".", ",")

    def fmt_percent(self, val, digits=2):
        return f"{val:.{digits}f}%".replace(".", ",")

    def fmt_int(self, val):
        return str(int(round(val)))


def main():
    root = tk.Tk()
    try:
        ttk.Style().theme_use("clam")
    except Exception:
        pass
    GH180App(root)
    root.mainloop()


if __name__ == "__main__":
    main()