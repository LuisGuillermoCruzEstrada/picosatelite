import sys
import serial
import numpy as np
from PyQt6 import QtWidgets, QtCore
from monitor import Ui_MainWindow
import pyqtgraph.opengl as gl

# Puerto serial de entrada
SERIAL_PORT = 'COM5'
BAUDRATE = 9600

# ---------- Clase Giroscopio 3D ----------
class Gyroscope3D(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simulador de Giroscopio 3D")
        self.layout = QtWidgets.QVBoxLayout()
        self.setLayout(self.layout)

        self.view = gl.GLViewWidget()
        self.view.setCameraPosition(distance=10)
        self.layout.addWidget(self.view)

        self.cube = self.create_cube(size=2.0)
        self.view.addItem(self.cube)

        # Ángulos iniciales
        self.roll = 0
        self.pitch = 0
        self.yaw = 0

    def create_cube(self, size=1.0):
        verts = np.array([
            [1, 1, -1],
            [1, -1, -1],
            [-1, -1, -1],
            [-1, 1, -1],
            [1, 1, 1],
            [1, -1, 1],
            [-1, -1, 1],
            [-1, 1, 1]
        ]) * size * 0.5

        faces = np.array([
            [0, 1, 2], [0, 2, 3],
            [4, 0, 3], [4, 3, 7],
            [5, 4, 7], [5, 7, 6],
            [1, 5, 6], [1, 6, 2],
            [4, 5, 1], [4, 1, 0],
            [2, 6, 7], [2, 7, 3]
        ])

        colors = np.array([[1, 0.5, 0.2, 1]] * len(faces))  # naranja

        meshdata = gl.MeshData(vertexes=verts, faces=faces, faceColors=colors)
        cube = gl.GLMeshItem(meshdata=meshdata, smooth=False, drawFaces=True, drawEdges=True, edgeColor=(0, 0, 0, 1))
        return cube

    def update_rotation_from_serial(self, gx, gy, gz):
        self.roll = gx
        self.pitch = gy
        self.yaw = gz

        self.cube.resetTransform()
        self.cube.rotate(self.roll, 1, 0, 0)
        self.cube.rotate(self.pitch, 0, 1, 0)
        self.cube.rotate(self.yaw, 0, 0, 1)

# ---------- Hilo de lectura serial ----------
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

# ---------- Ventana principal ----------
class MainWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)
        self.setWindowTitle("Monitor Principal")

        # Crear y mostrar ventana del giroscopio 3D
        self.gyro3d = Gyroscope3D()
        self.gyro3d.show()

        # Hilo serial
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

            # Actualizar giroscopio 3D
            self.gyro3d.update_rotation_from_serial(gyro['gx'], gyro['gy'], gyro['gz'])

        except Exception as e:
            print("[ERROR al actualizar UI]", e)

# ---------- Ejecutar aplicación ----------
if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
