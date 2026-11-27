import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
import socket
import platform
import os

from networking import NetworkServer, tcp_test, udp_test
from agent import NetworkTroubleshootingAgent

HOST = "127.0.0.1"
TCP_PORT = 50501
UDP_PORT = 50502

class NetworkMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Network Monitor | TCP + UDP + AI Agent")
        self.root.geometry("940x680")
        self.root.minsize(820, 600)
        self.server = NetworkServer(HOST, TCP_PORT, UDP_PORT)
        self.server_started = False
        self.agent = NetworkTroubleshootingAgent()
        self.last_results = {}
        self._style()
        self._build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def _style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"))
        style.configure("Sub.TLabel", font=("Segoe UI", 10))
        style.configure("Metric.TLabel", font=("Segoe UI", 17, "bold"))
        style.configure("Card.TLabelframe", padding=12)
        style.configure("Card.TLabelframe.Label", font=("Segoe UI", 10, "bold"))
        style.configure("Action.TButton", padding=8)

    def _build_ui(self):
        outer = ttk.Frame(self.root, padding=18)
        outer.pack(fill="both", expand=True)

        header = ttk.Frame(outer)
        header.pack(fill="x")
        ttk.Label(header, text="Smart Network Monitor", style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="Live TCP / UDP diagnostics with an agentic troubleshooting assistant",
                  style="Sub.TLabel").pack(anchor="w", pady=(3, 12))

        status_row = ttk.Frame(outer)
        status_row.pack(fill="x", pady=(0, 12))
        self.server_status = tk.StringVar(value="Server: stopped")
        ttk.Label(status_row, textvariable=self.server_status).pack(side="left")
        ttk.Button(status_row, text="Start local test server", command=self.start_server,
                   style="Action.TButton").pack(side="right")

        metrics = ttk.Frame(outer)
        metrics.pack(fill="x", pady=(0, 12))
        self.tcp_var = tk.StringVar(value="Not tested")
        self.udp_var = tk.StringVar(value="Not tested")
        self.loss_var = tk.StringVar(value="—")
        self.status_var = tk.StringVar(value="Waiting for tests")
        for title, var in [
            ("TCP round trip", self.tcp_var),
            ("UDP round trip", self.udp_var),
            ("UDP packet loss", self.loss_var),
            ("Overall status", self.status_var),
        ]:
            card = ttk.LabelFrame(metrics, text=title, style="Card.TLabelframe")
            card.pack(side="left", fill="both", expand=True, padx=(0, 8))
            ttk.Label(card, textvariable=var, style="Metric.TLabel").pack(anchor="w")

        actions = ttk.Frame(outer)
        actions.pack(fill="x", pady=(0, 12))
        ttk.Button(actions, text="Run TCP test", command=self.run_tcp, style="Action.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Run UDP test (10 packets)", command=self.run_udp, style="Action.TButton").pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Run full diagnostics + AI analysis", command=self.run_full, style="Action.TButton").pack(side="left")

        notebook = ttk.Notebook(outer)
        notebook.pack(fill="both", expand=True)

        diag_tab = ttk.Frame(notebook, padding=12)
        agent_tab = ttk.Frame(notebook, padding=12)
        notebook.add(diag_tab, text="Diagnostics log")
        notebook.add(agent_tab, text="AI troubleshooting agent")

        ttk.Label(diag_tab, text="Communication and measurement events").pack(anchor="w")
        self.log = tk.Text(diag_tab, height=18, wrap="word", state="disabled", font=("Consolas", 9))
        self.log.pack(fill="both", expand=True, pady=(8, 0))

        ttk.Label(agent_tab, text="The agent gathers test results, selects diagnostic checks, and explains findings.",
                  wraplength=820).pack(anchor="w")
        self.agent_output = tk.Text(agent_tab, height=18, wrap="word", state="disabled", font=("Segoe UI", 10))
        self.agent_output.pack(fill="both", expand=True, pady=(8, 0))
        ttk.Label(outer, text=f"Local demo endpoint: {HOST}  |  TCP {TCP_PORT}  |  UDP {UDP_PORT}",
                  style="Sub.TLabel").pack(anchor="w", pady=(10, 0))

        self._log("Ready. Start the local test server, then run TCP and UDP tests.")

    def _append(self, widget, message):
        widget.configure(state="normal")
        widget.insert("end", message + "\n")
        widget.see("end")
        widget.configure(state="disabled")

    def _log(self, message):
        stamp = time.strftime("%H:%M:%S")
        self._append(self.log, f"[{stamp}] {message}")

    def _agent_text(self, message):
        self._append(self.agent_output, message)

    def start_server(self):
        if self.server_started:
            self._log("Server is already running.")
            return
        try:
            self.server.start()
            self.server_started = True
            self.server_status.set(f"Server: running on {HOST}")
            self._log(f"Started TCP ({TCP_PORT}) and UDP ({UDP_PORT}) server listeners.")
        except OSError as exc:
            messagebox.showerror("Could not start server", str(exc))
            self._log(f"Server start failed: {exc}")

    def _ensure_server(self):
        if not self.server_started:
            self.start_server()
        return self.server_started

    def run_tcp(self):
        if not self._ensure_server():
            return
        threading.Thread(target=self._tcp_worker, daemon=True).start()

    def _tcp_worker(self):
        try:
            result = tcp_test(HOST, TCP_PORT)
            self.last_results["tcp"] = result
            self.root.after(0, lambda: self.tcp_var.set(f'{result["rtt_ms"]:.2f} ms'))
            self.root.after(0, lambda: self._log(f'TCP: connected, sent {result["bytes_sent"]} bytes, echoed {result["bytes_received"]} bytes in {result["rtt_ms"]:.2f} ms.'))
        except Exception as exc:
            self.last_results["tcp"] = {"ok": False, "error": str(exc)}
            self.root.after(0, lambda: self.tcp_var.set("Failed"))
            self.root.after(0, lambda: self._log(f"TCP test failed: {exc}"))

    def run_udp(self):
        if not self._ensure_server():
            return
        threading.Thread(target=self._udp_worker, daemon=True).start()

    def _udp_worker(self):
        try:
            result = udp_test(HOST, UDP_PORT, count=10)
            self.last_results["udp"] = result
            self.root.after(0, lambda: self.udp_var.set(
                f'{result["average_rtt_ms"]:.2f} ms' if result["received"] else "No response"))
            self.root.after(0, lambda: self.loss_var.set(f'{result["packet_loss_percent"]:.0f}%'))
            self.root.after(0, lambda: self._log(
                f'UDP: sent {result["sent"]}, received {result["received"]}, '
                f'loss {result["packet_loss_percent"]:.0f}%, average RTT {result["average_rtt_ms"]:.2f} ms.'))
        except Exception as exc:
            self.last_results["udp"] = {"ok": False, "error": str(exc)}
            self.root.after(0, lambda: self.udp_var.set("Failed"))
            self.root.after(0, lambda: self._log(f"UDP test failed: {exc}"))

    def run_full(self):
        if not self._ensure_server():
            return
        self._log("Running full diagnostics...")
        def worker():
            results = {}
            try:
                results["tcp"] = tcp_test(HOST, TCP_PORT)
            except Exception as exc:
                results["tcp"] = {"ok": False, "error": str(exc)}
            try:
                results["udp"] = udp_test(HOST, UDP_PORT, count=10)
            except Exception as exc:
                results["udp"] = {"ok": False, "error": str(exc)}
            results["system"] = {
                "platform": platform.platform(),
                "hostname": socket.gethostname(),
            }
            self.last_results = results
            report = self.agent.analyze(results)
            self.root.after(0, lambda: self._show_full_results(results, report))
        threading.Thread(target=worker, daemon=True).start()

    def _show_full_results(self, results, report):
        tcp = results.get("tcp", {})
        udp = results.get("udp", {})
        self.tcp_var.set(f'{tcp["rtt_ms"]:.2f} ms' if tcp.get("ok") else "Failed")
        self.udp_var.set(f'{udp["average_rtt_ms"]:.2f} ms' if udp.get("received") else "No response")
        self.loss_var.set(f'{udp["packet_loss_percent"]:.0f}%' if "packet_loss_percent" in udp else "—")
        self.status_var.set(report["status"])
        self._log("Full diagnostics completed. Agent generated an analysis.")
        self._agent_text(report["summary"])
        for action in report["actions"]:
            self._agent_text(f"• {action}")
        self._agent_text("\nAgent workflow: observe results → choose relevant checks → evaluate evidence → recommend next action.")

    def on_close(self):
        try:
            self.server.stop()
        except Exception:
            pass
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = NetworkMonitorApp(root)
    root.mainloop()
