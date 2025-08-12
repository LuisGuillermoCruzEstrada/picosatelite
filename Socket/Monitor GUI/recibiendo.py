import serial
import serial.tools.list_ports

def detectar_puerto_arduino():
    puertos = serial.tools.list_ports.comports()
    for p in puertos:
        if "Arduino" in p.description or "CH340" in p.description:
            print(f"[INFO] Arduino detectado en: {p.device}")
            return p.device
    print("[ERROR] No se encontró un dispositivo Arduino.")
    return None

def leer_datos_serial():
    puerto = detectar_puerto_arduino()
    if not puerto:
        return

    try:
        with serial.Serial(puerto, 9600, timeout=2) as ser:
            print("[INFO] Escuchando datos... presiona Ctrl+C para salir.")
            while True:
                linea = ser.readline().decode('utf-8').strip()
                if linea:
                    print("[RECEBIDO]", linea)
                    campos = linea.split(',')
                    if len(campos) == 10:
                        temp = float(campos[0])
                        hum = float(campos[1])
                        ax, ay, az = int(campos[2]), int(campos[3]), int(campos[4])
                        gx, gy, gz = int(campos[5]), int(campos[6]), int(campos[7])
                        lat, lng = float(campos[8]), float(campos[9])
                        print(f"Temp: {temp}°C, Hum: {hum}%, Acel: ({ax},{ay},{az}), Giro: ({gx},{gy},{gz}), GPS: ({lat}, {lng})")
                    else:
                        print("[ADVERTENCIA] Formato de datos inesperado.")
    except serial.SerialException as e:
        print("[ERROR] No se pudo abrir el puerto serial:", e)
    except KeyboardInterrupt:
        print("\n[INFO] Lectura interrumpida por el usuario.")

if __name__ == "__main__":
    leer_datos_serial()
