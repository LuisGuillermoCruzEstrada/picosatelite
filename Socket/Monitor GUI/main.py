import sys
import serial
from PyQt6 import QtWidgets, QtGui, QtCore
from monitor import Ui_MainWindow
from gyroscope_ui import Ui_GyroWindow

# Ajusta esto con el puerto correcto
SERIAL_PORT = 'COM5'
BAUDRATE = 9600

class SerialThread(QtCore.QThread):
    data_received = QtCore.pyqtSignal(dict)

    def run(self):
        try:
            with serial.Serial(SERIAL_PORT, BAUDRATE, timeout=1) as ser:
                print(f"[INFO] Escuchando en {SERIAL_PORT}...")
                while True:
                    line = ser.readline().decode('utf-8').strip()
                    if line:
                        parts = line.split(',')
                        if len(parts) == 10:
                            try:
                                datos = {
                                    "temp": float(parts[0]),
                                    "hum": float(parts[1]),
                                    "acel": {
                                        "ax": int(parts[2]),
                                        "ay": int(parts[3]),
                                        "az": int(parts[4])
                                    },
                                    "gyro": {
                                        "gx": int(parts[5]),
                                        "gy": int(parts[6]),
                                        "gz": int(parts[7])
                                    },
                                    "lat": float(parts[8]),
                                    "lng": float(parts[9]),
                                    "trama": line
                                }
                                self.data_received.emit(datos)
                            except ValueError as e:
                                print("[ERROR] Conversión de datos:", e)
                        else:
                            print("[WARN] Línea con formato incorrecto:", line)
        except serial.SerialException as e:
            print("[ERROR] No se pudo abrir el puerto serial:", e)

class GyroWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_GyroWindow()
        self.ui.setupUi(self)
        self.setWindowTitle("Giroscopio")

        # Cargar imagen del giroscopio
        self.original_pixmap = QtGui.QPixmap("gyroscope.png")
        self.ui.label_image.setPixmap(self.original_pixmap)

    def update_gyro(self, gx, gy, gz):
        self.ui.label_values.setText(f"gx = {gx}, gy = {gy}, gz = {gz}")
        transform = QtGui.QTransform()
        transform.rotate(gz)  # Solo rotamos sobre Z para visualizar
        rotated_pixmap = self.original_pixmap.transformed(transform, QtCore.Qt.TransformationMode.SmoothTransformation)
        self.ui.label_image.setPixmap(rotated_pixmap)

class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setWindowTitle("Monitor Principal")

        # Crear y mostrar la ventana del giroscopio
        self.gyro_window = GyroWindow()
        self.gyro_window.show()

        # Iniciar hilo de lectura serial
        self.serial_thread = SerialThread()
        self.serial_thread.data_received.connect(self.update_ui)
        self.serial_thread.start()

    def update_ui(self, datos):
        try:
            acel = datos['acel']
            gyro = datos['gyro']

            self.ui.statbat_value.setText(f"x = {acel['ax']}  y = {acel['ay']}  z = {acel['az']}")
            self.ui.remcapacity_value.setText(f"Roll = {gyro['gx']}  Pitch = {gyro['gy']}  Yaw = {gyro['gz']}")
            self.ui.voc_value.setText(f"{datos['temp']} °C")
            self.ui.vt_value.setText(f"{datos['hum']} %")
            self.ui.esr_value.setText(str(datos['lat']))
            self.ui.current_value.setText(str(datos['lng']))

            # Enviar datos al giroscopio
            self.gyro_window.update_gyro(gyro['gx'], gyro['gy'], gyro['gz'])

        except Exception as e:
            print("[ERROR al actualizar UI]", e)

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
