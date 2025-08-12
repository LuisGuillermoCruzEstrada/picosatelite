from PyQt6 import QtWidgets, QtGui, QtCore

class Ui_GyroWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setWindowTitle("Simulador de Giroscopio")
        MainWindow.resize(400, 400)

        self.centralwidget = QtWidgets.QWidget(parent=MainWindow)
        MainWindow.setCentralWidget(self.centralwidget)

        self.layout = QtWidgets.QVBoxLayout(self.centralwidget)

        self.label_image = QtWidgets.QLabel()
        self.label_image.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.label_image)

        # Etiqueta para mostrar los valores gx, gy, gz
        self.label_values = QtWidgets.QLabel("gx = 0, gy = 0, gz = 0")
        self.label_values.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        self.layout.addWidget(self.label_values)
