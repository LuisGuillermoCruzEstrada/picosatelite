import sys
import numpy as np
from PyQt6 import QtWidgets, QtCore
import pyqtgraph.opengl as gl
import pyqtgraph as pg


class Gyroscope3D(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Simulador de Giroscopio 3D")
        self.layout = QtWidgets.QVBoxLayout()
        self.setLayout(self.layout)

        # Crear el widget de vista 3D
        self.view = gl.GLViewWidget()
        self.view.setCameraPosition(distance=10)
        self.layout.addWidget(self.view)

        # Crear un cubo 3D para representar el objeto girando
        self.cube = self.create_cube(size=2.0)
        self.view.addItem(self.cube)

        # Timer para actualizar con valores aleatorios
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.update_rotation)
        self.timer.start(100)  # cada 100 ms

        # Inicializar ángulos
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
            [0, 1, 2],
            [0, 2, 3],
            [4, 0, 3],
            [4, 3, 7],
            [5, 4, 7],
            [5, 7, 6],
            [1, 5, 6],
            [1, 6, 2],
            [4, 5, 1],
            [4, 1, 0],
            [2, 6, 7],
            [2, 7, 3]
        ])

        colors = np.array([[1, 0.5, 0.2, 1]] * len(faces))  # naranja

        meshdata = gl.MeshData(vertexes=verts, faces=faces, faceColors=colors)
        cube = gl.GLMeshItem(meshdata=meshdata, smooth=False, drawFaces=True, drawEdges=True, edgeColor=(0, 0, 0, 1))
        return cube

    def update_rotation(self):
        # Simulamos valores aleatorios (puedes sustituirlos por los valores reales del giroscopio)
        self.roll += np.random.uniform(-2, 2)
        self.pitch += np.random.uniform(-2, 2)
        self.yaw += np.random.uniform(-2, 2)

        # Convertir a radianes
        r = np.radians(self.roll)
        p = np.radians(self.pitch)
        y = np.radians(self.yaw)

        # Matriz de rotación combinada
        rot_matrix = self.euler_to_matrix(r, p, y)
        self.cube.resetTransform()
        self.cube.rotate(self.roll, 1, 0, 0)
        self.cube.rotate(self.pitch, 0, 1, 0)
        self.cube.rotate(self.yaw, 0, 0, 1)

    def euler_to_matrix(self, roll, pitch, yaw):
        # Esta función no se usa directamente aquí, pero puede ayudarte si luego quieres aplicar una matriz de rotación.
        Rx = np.array([
            [1, 0, 0],
            [0, np.cos(roll), -np.sin(roll)],
            [0, np.sin(roll), np.cos(roll)]
        ])
        Ry = np.array([
            [np.cos(pitch), 0, np.sin(pitch)],
            [0, 1, 0],
            [-np.sin(pitch), 0, np.cos(pitch)]
        ])
        Rz = np.array([
            [np.cos(yaw), -np.sin(yaw), 0],
            [np.sin(yaw), np.cos(yaw), 0],
            [0, 0, 1]
        ])
        return Rz @ Ry @ Rx


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = Gyroscope3D()
    window.show()
    sys.exit(app.exec())
