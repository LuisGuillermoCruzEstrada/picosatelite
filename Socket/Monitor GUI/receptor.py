import socket
import json

HOST = 'localhost'
PORT = 5000

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((HOST, PORT))
        buffer = ""
        while True:
            data = s.recv(1024).decode()
            if not data:
                break
            buffer += data
            while '\n' in buffer:
                linea, buffer = buffer.split('\n', 1)
                try:
                    datos = json.loads(linea)
                    print("[RECEPTOR] Datos recibidos:")
                    print(f"  Temp: {datos['temp']} °C")
                    print(f"  Hum: {datos['hum']} %")
                    print(f"  Acel: ax={datos['acel']['ax']}, ay={datos['acel']['ay']}, az={datos['acel']['az']}")
                    print(f"  Gyro: gx={datos['gyro']['gx']}, gy={datos['gyro']['gy']}, gz={datos['gyro']['gz']}")
                    print(f"  GPS : lat={datos['lat']}, lng={datos['lng']}")
                    print(f"  Trama: {datos['trama']}")
                    print("-" * 40)
                except json.JSONDecodeError:
                    print("Error al decodificar JSON")

if __name__ == "__main__":
    main()
