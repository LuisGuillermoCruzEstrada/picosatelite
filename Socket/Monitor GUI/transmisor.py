import socket
import random
import time
import json

HOST = 'localhost'
PORT = 5000

def generar_datos():
    datos = {
        "temp": round(random.uniform(0, 10), 2),
        "hum": round(random.uniform(0, 10), 2),
        "acel": {
            "ax": round(random.uniform(0, 10), 2),
            "ay": round(random.uniform(0, 10), 2),
            "az": round(random.uniform(0, 10), 2),
        },
        "gyro": {
            "gx": round(random.uniform(0, 10), 2),
            "gy": round(random.uniform(0, 10), 2),
            "gz": round(random.uniform(0, 10), 2),
        },
        "lat": f"{random.uniform(-90, 90):.6f}",
        "lng": f"{random.uniform(-180, 180):.6f}",
    }
    datos["trama"] = json.dumps(datos)
    return datos

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, PORT))
        s.listen()
        print(f"[EMISOR] Esperando conexión en {HOST}:{PORT}")
        conn, addr = s.accept()
        with conn:
            print(f"[EMISOR] Conectado por {addr}")
            while True:
                datos = generar_datos()
                mensaje = json.dumps(datos).encode()
                conn.sendall(mensaje + b'\n')
                print("[EMISOR] Datos enviados:", datos["trama"])
                time.sleep(1)  # 1 segundo entre envíos

if __name__ == "__main__":
    main()
