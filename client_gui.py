#!/usr/bin/env python3
"""
client_gui.py
Простой GUI-клиент на tkinter. Отправляет JSON {"number": "..."} серверу и
отображает полученные представления.
"""
import socket
import json
import tkinter as tk
from tkinter import ttk, messagebox

SERVER_HOST = "127.0.0.1"  # по умолчанию локальный сервер
SERVER_PORT = 50007

TIMEOUT_SECONDS = 5

class ConverterClientApp:
    def __init__(self, root):
        self.root = root
        root.title("Decimal → Binary/Octal/Hex Converter (Client)")

        frm = ttk.Frame(root, padding=12)
        frm.grid()

        ttk.Label(frm, text="Десятичное целое число:").grid(column=0, row=0, sticky="w")
        self.entry_number = ttk.Entry(frm, width=30)
        self.entry_number.grid(column=0, row=1, sticky="w")

        ttk.Label(frm, text="Адрес сервера (host:port):").grid(column=0, row=2, sticky="w", pady=(8,0))
        hfrm = ttk.Frame(frm)
        hfrm.grid(column=0, row=3, sticky="w")
        self.entry_host = ttk.Entry(hfrm, width=18)
        self.entry_host.insert(0, SERVER_HOST)
        self.entry_host.grid(column=0, row=0, padx=(0,8))
        self.entry_port = ttk.Entry(hfrm, width=6)
        self.entry_port.insert(0, str(SERVER_PORT))
        self.entry_port.grid(column=1, row=0)

        self.btn_convert = ttk.Button(frm, text="Перевести", command=self.on_convert)
        self.btn_convert.grid(column=0, row=4, pady=(10,0), sticky="w")

        sep = ttk.Separator(frm, orient="horizontal")
        sep.grid(column=0, row=5, sticky="ew", pady=10)

        self.result_text = tk.Text(frm, height=6, width=60, state="disabled", wrap="word")
        self.result_text.grid(column=0, row=6)

    def append_result(self, text: str):
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, text)
        self.result_text.configure(state="disabled")

    def validate_input(self, s: str):
        if s is None:
            return False, "Пустое поле."
        s = s.strip()
        if s == "":
            return False, "Пожалуйста, введите десятичное целое число."
        # допускаем + и - перед цифрами
        if s[0] in ("+", "-"):
            s2 = s[1:]
            if s2 == "":
                return False, "Неполный ввод: только знак без цифр."
        else:
            s2 = s
        if not s2.isdigit():
            return False, "Неверный формат: введите только десятичную целую запись (0-9), допускается знак + или -."
        # Можно добавить проверку на длину > 1000 символов и т.д.
        if len(s) > 1000:
            return False, "Число слишком длинное."
        return True, ""

    def on_convert(self):
        num = self.entry_number.get()
        valid, err = self.validate_input(num)
        if not valid:
            messagebox.showerror("Ошибка ввода", err)
            return

        host = self.entry_host.get().strip()
        port_s = self.entry_port.get().strip()
        try:
            port = int(port_s)
            if not (1 <= port <= 65535):
                raise ValueError()
        except Exception:
            messagebox.showerror("Ошибка", "Неверный порт сервера.")
            return

        payload = {"number": num}
        try:
            with socket.create_connection((host, port), timeout=TIMEOUT_SECONDS) as sock:
                sock.settimeout(TIMEOUT_SECONDS)
                data = json.dumps(payload, ensure_ascii=False).encode('utf-8')
                sock.sendall(data)
                resp_bytes = sock.recv(4096)
                if not resp_bytes:
                    raise ConnectionError("Пустой ответ от сервера.")
                try:
                    resp = json.loads(resp_bytes.decode('utf-8'))
                except Exception:
                    raise ValueError("Невалидный ответ сервера (не JSON).")
                if not isinstance(resp, dict):
                    raise ValueError("Формат ответа сервера неверный.")
                if resp.get("ok"):
                    binary = resp.get("binary", "<нет>")
                    octal = resp.get("octal", "<нет>")
                    hexa = resp.get("hex", "<нет>")
                    out = f"Результаты для {num}:\n\nДвоичное: {binary}\nВосьмеричное: {octal}\nШестнадцатеричное: {hexa}"
                    self.append_result(out)
                else:
                    err_msg = resp.get("error", "Неизвестная ошибка на сервере.")
                    messagebox.showerror("Ошибка от сервера", err_msg)
        except socket.timeout:
            messagebox.showerror("Ошибка соединения", f"Таймаут соединения с {host}:{port}.")
        except ConnectionRefusedError:
            messagebox.showerror("Ошибка соединения", f"Соединение отклонено сервером {host}:{port}.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось получить ответ: {e}")

def main():
    root = tk.Tk()
    app = ConverterClientApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
Ё