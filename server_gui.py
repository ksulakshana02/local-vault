import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os
import threading
import webbrowser
import qrcode
from PIL import Image, ImageTk


class ServerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("LocalVault")
        self.root.geometry("420x320")
        self.root.resizable(False, False)
        self.process = None
        self.build_ui()

    def build_ui(self):
        tk.Label(self.root, text="LOCAL VAULT", font=("Courier", 24, "bold"), fg="#0f0", bg="#000").pack(pady=20)
        self.status = tk.Label(self.root, text="Stopped", font=("Courier", 14), fg="#f00", bg="#000")
        self.status.pack(pady=10)
        tk.Button(self.root, text="▶ START SERVER", command=self.start_server, font=("Courier", 12), bg="#000", fg="#0f0", bd=2, relief="raised", width=20, height=2).pack(pady=10)
        tk.Button(self.root, text="⏹ STOP SERVER", command=self.stop_server, font=("Courier", 12), bg="#000", fg="#f80", bd=2, relief="raised", width=20, height=2).pack(pady=5)
        tk.Button(self.root, text="🌐 OPEN BROWSER", command=self.open_browser, font=("Courier", 12), bg="#000", fg="#0f0", bd=2, relief="raised", width=20, height=2).pack(pady=5)
        tk.Button(self.root, text="❌ QUIT", command=self.on_closing, font=("Courier", 12), bg="#000", fg="#f00", bd=2, relief="raised", width=20, height=2).pack(pady=20)


    def start_server(self):
        if self.process and self.process.poll() is None:
            messagebox.showinfo("Info", "Already running.")
            return
        def run_server():
            os.chdir(os.path.dirname(os.path.abspath(__file__)))
            cmd = [sys.executable, "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
            self.process = subprocess.Popen(cmd)
            self.root.after(0, self.check_status)
        threading.Thread(target=run_server, daemon=True).start()

    def stop_server(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=3)
            except:
                self.process.kill()
            self.process = None
        self.check_status()

    def check_status(self):
        if self.process and self.process.poll() is None:
            self.status.config(text="🟢 Running (localhost:8000)", fg="#0f0")
        else:
            self.status.config(text="🔴 Stopped", fg="#f00")
        self.root.after(2000, self.check_status)

    def open_browser(self):
        webbrowser.open("http://localhost:8000")

    def on_closing(self):
        self.stop_server()
        self.root.destroy()

if __name__ == "__main__":
    app = ServerApp()
    app.root.mainloop()