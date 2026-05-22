from PySide6.QtCore import Qt

from viewport_app import Viewport
from PanelInspector import PanelInspector
from PySide6.QtWidgets import *
from PySide6.QtCore import Signal, Slot

class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ventana_3D = Viewport()
        self.setWindowTitle("Visor 3D")
        self.resize(800, 600)

        #Widgets
        widget_central = QWidget()
        self.setCentralWidget(widget_central)
        layout_horizontal = QHBoxLayout(widget_central)
        layout_horizontal.setContentsMargins(10, 10, 10, 10)
        layout_horizontal.setSpacing(10)

        self.panel_inspector = PanelInspector(self.ventana_3D)
        layout_horizontal.addWidget(self.panel_inspector, stretch=1)

        self.contenedor_3D = QWidget.createWindowContainer(self.ventana_3D)
        layout_horizontal.addWidget(self.contenedor_3D,stretch=3)

        self.ventana_3D.objeto_seleccionado_signal.connect(self.panel_inspector.seleccionar_item)



