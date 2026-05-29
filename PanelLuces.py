from PySide6 import QtCore
from PySide6.QtGui import QColor
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from trimesh import collision


class PanelLuces(QWidget):
    def __init__(self,ventana_3d,parent=None):
        super(PanelLuces,self).__init__(parent)
        self.ventana_3d = ventana_3d

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(15)
        layout_principal.setAlignment(Qt.AlignTop)

        self.grupo_propiedades_luz =  QGroupBox("Posición")
        layout_propiedades = QGridLayout(self.grupo_propiedades_luz)
        layout_propiedades.setSpacing(0)


        layout_propiedades.addWidget(QLabel("X:"), 0, 0)
        self.spin_trans_x = QDoubleSpinBox()
        self.spin_trans_x.setMaximumWidth(75)
        self.spin_trans_x.setRange(-200, 200)
        self.spin_trans_x.setSuffix(" u")
        self.spin_trans_x.setSingleStep(1.0)
        layout_propiedades.addWidget(self.spin_trans_x, 0, 1)

        # EJE Y
        layout_propiedades.addWidget(QLabel("Y:"), 0, 2)
        self.spin_trans_y = QDoubleSpinBox()
        self.spin_trans_y.setMaximumWidth(75)
        self.spin_trans_y.setRange(-200, 200)
        self.spin_trans_y.setSuffix(" u")
        self.spin_trans_y.setSingleStep(1.0)
        layout_propiedades.addWidget(self.spin_trans_y, 0, 3)

        # EJE z
        layout_propiedades.addWidget(QLabel("Z:"), 0, 4)
        self.spin_trans_z = QDoubleSpinBox()
        self.spin_trans_z.setMaximumWidth(75)
        self.spin_trans_z.setRange(-200, 200)
        self.spin_trans_z.setSuffix(" u")
        self.spin_trans_z.setSingleStep(1.0)
        layout_propiedades.addWidget(self.spin_trans_z, 0, 5)

        grupo_intensidad = QGroupBox("Intensidad de Luz")
        layout_intensidad = QGridLayout(grupo_intensidad)
        self.slider_intensidad = QSlider(Qt.Horizontal)
        self.slider_intensidad.setRange(0, 100)
        self.slider_intensidad.setValue(1)
        layout_intensidad.addWidget(self.slider_intensidad, 0, 1)

        self.grupo_color = QGroupBox("Color")
        self.layout_color = QGridLayout(self.grupo_color)
        self.bnt_color = QPushButton()
        self.bnt_color.setFixedHeight(25)
        self.layout_color.addWidget(self.bnt_color, 0, 1)







        layout_principal.addWidget(self.grupo_propiedades_luz)
        layout_principal.addWidget(grupo_intensidad)
        layout_principal.addWidget(self.grupo_color)

        self.spin_trans_x.valueChanged.connect(self.actualizar_posicion_luz)
        self.spin_trans_y.valueChanged.connect(self.actualizar_posicion_luz)
        self.spin_trans_z.valueChanged.connect(self.actualizar_posicion_luz)

        self.slider_intensidad.valueChanged.connect(self.actualizar_intensidad)
        self.bnt_color.clicked.connect(self.abrir_selector_color)

    def actualizar_posicion_luz (self):

        nombre = self.ventana_3d.objeto_activo.nombre
        if nombre is None:
            return
        print(len(self.ventana_3d.luces_escena))
        objeto_activo = None
        for luz in self.ventana_3d.luces_escena:
            if luz.nombre == nombre:
                objeto_activo = luz
                break

        print(objeto_activo)
        trans_x = self.spin_trans_x.value()
        trans_y = self.spin_trans_y.value()
        trans_z = self.spin_trans_z.value()

        objeto_activo.posicion = (trans_x, trans_y, trans_z)


    def actualizar_interfaz (self):

        objeto_activo = self.ventana_3d.objeto_activo

        if objeto_activo is not None and objeto_activo.tipo == "luz":
            print("en actualizar_interfaz")
            print(objeto_activo.nombre)
            self.spin_trans_x.blockSignals(True)
            self.spin_trans_y.blockSignals(True)
            self.spin_trans_z.blockSignals(True)

            self.spin_trans_x.setValue(objeto_activo.posicion[0])
            self.spin_trans_y.setValue(objeto_activo.posicion[1])
            self.spin_trans_z.setValue(objeto_activo.posicion[2])

            self.spin_trans_x.blockSignals(False)
            self.spin_trans_y.blockSignals(False)
            self.spin_trans_z.blockSignals(False)

            self.slider_intensidad.blockSignals(True)
            self.slider_intensidad.setValue(objeto_activo.intensidad)
            self.slider_intensidad.blockSignals(False)

            color_luz = objeto_activo.color

            r = int(color_luz[0]*255)
            g = int (color_luz[1]*255)
            b = int (color_luz[2]*255)

            self.bnt_color.setStyleSheet(
                f"background-color: rgb({r}, {g}, {b}); border: 1px solid #3d3d3d;")

    def actualizar_intensidad(self,entero):
        valor_float = entero * 1.0
        luz_activa = self.ventana_3d.objeto_activo
        luz_activa.intensidad = valor_float

    def abrir_selector_color(self):
        objeto_activo = self.ventana_3d.objeto_activo
        if objeto_activo is None or objeto_activo.tipo != "luz":
            return

        color_inicial = QColor()
        color_inicial.setRgbF(objeto_activo.color[0], objeto_activo.color[1], objeto_activo.color[2])

        color_seleccionado =QColorDialog.getColor(color_inicial,self,"Color de la luz")

        if color_seleccionado.isValid():
            objeto_activo.color = (color_seleccionado.redF(), color_seleccionado.greenF(), color_seleccionado.blueF())

            self.bnt_color.setStyleSheet(f"background-color: {color_seleccionado.name()}; border: 1px solid #3d3d3d;")




