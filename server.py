#!/usr/bin/env python3
"""
server.py
Многопоточный TCP-сервер, принимающий JSON-запросы вида {"number": "123"}
и возвращающий JSON-ответ:
{"ok": true, "binary": "0b1111011", "octal": "0o173", "hex": "0x7b"}
или {"ok": false, "error": "сообщение об ошибке"}
"""
import socket
import threading
import json
import traceback

HOST = "0.0.0.0"   # слушать все интерфейсы
PORT = 50007       # порт сервера (можно изменить)

def convert_decimal_string(s: str):
    """
    Попытка преобразовать строку в целое число и вернуть конверсии.
    Поддерживаем отрицательные числа.
    """
    try:
        # допускаем знаковые целые: без дробной части
        if not isinstance(s, str):
            raise ValueError("Ожидалась строка.")
        s_stripped = s.strip()
        if s_stripped == "":
            raise ValueError("Пустая строка.")
        # Можно поддержать числа с + или - в начале
        if s_stripped[0] == '+':
            s_int = int(s_stripped[1:], 10)
        else:
            s_int = int(s_stripped, 10)
    except ValueError as e:
        raise ValueError(f"Неверный формат десятичного целого числа: {e}")

    # Форматы с префиксами для явности
    binary = bin(s_int)
    octal = oct(s_int)
    hexa = hex(s_int)

    return {"binary": binary, "octal": octal, "hex": hexa}

def handle_client(conn: socket.socket, addr):
    with conn:
        try:
            # Небольшой протокол: читаем до 4096 байт, ожидаем JSON
            data = conn.recv(4096)
            if not data:
                return
            try:
                payload = json.loads(data.decode('utf-8'))
            except Exception:
                resp = {"ok": False, "error": "Невалидный JSON в запросе."}
                conn.sendall(json.dumps(resp, ensure_ascii=False).encode('utf-8'))
                return

            if "number" not in payload:
                resp = {"ok": False, "error": "Ключ 'number' отсутствует в запросе."}
                conn.sendall(json.dumps(resp, ensure_ascii=False).encode('utf-8'))
                return

            try:
                results = convert_decimal_string(payload["number"])
                resp = {"ok": True, **results}
            except ValueError as ve:
                resp = {"ok": False, "error": str(ve)}

            conn.sendall(json.dumps(resp, ensure_ascii=False).encode('utf-8'))

        except Exception as e:
            # Логируем на сервере, но возвращаем клиенту общее сообщение об ошибке
            print(f"Ошибка при обработке клиента {addr}: {e}")
            traceback.print_exc()
            try:
                err_resp = {"ok": False, "error": "Внутренняя ошибка сервера."}
                conn.sendall(json.dumps(err_resp, ensure_ascii=False).encode('utf-8'))
            except Exception:
                pass

def start_server(host=HOST, port=PORT):
    print(f"Запуск сервера на {host}:{port}")
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((host, port))
        s.listen()
        print("Сервер готов принимать соединения.")
        try:
            while True:
                conn, addr = s.accept()
                print(f"Принято соединение от {addr}")
                t = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
                t.start()
        except KeyboardInterrupt:
            print("Сервер остановлен клавиатурой.")
        except Exception as e:
            print(f"Критическая ошибка сервера: {e}")
            traceback.print_exc()

if __name__ == "__main__":
    start_server()
