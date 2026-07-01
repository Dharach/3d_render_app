import numpy as np
import math
from PySide6.QtGui import QColor
from PySide6.QtWidgets import *
from PySide6.QtCore import *



from Luz import LuzFoco, LuzPuntual, LuzDireccional


class PanelLucesBase(QWidget):
    luz_seleccionada_signal = Signal(str)
    def __init__(self,ventana_3d,parent=None):
        super(PanelLucesBase,self).__init__(parent)
        self.ventana_3d = ventana_3d

        self.layout_principal = QVBoxLayout(self)
        self.layout_principal.setContentsMargins(0, 0, 0, 0)
        self.layout_principal.setSpacing(15)
        self.layout_principal.setAlignment(Qt.AlignTop)

        self.area_scroll = QScrollArea()
        self.area_scroll.setWidgetResizable(True)
        self.area_scroll.setFrameShape(QFrame.NoFrame)
        self.area_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.area_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        self.contenedor_interno = QWidget()
        self.layout_interno = QVBoxLayout(self.contenedor_interno)
        self.layout_interno.setContentsMargins(10, 10, 10, 10)
        self.layout_interno.setSpacing(15)
        self.layout_interno.setAlignment(Qt.AlignTop)


        self.grupo_tipo_luz = QGroupBox("Tipo de Luz")
        layout_tipo_luz = QHBoxLayout(self.grupo_tipo_luz)
        layout_tipo_luz.setSpacing(0)
        layout_tipo_luz.setAlignment(Qt.AlignLeft)

        lbl_tipo = QLabel("Tipo: ")
        layout_tipo_luz.addWidget(lbl_tipo)
        self.desplegable_tipo_luz = QComboBox()
        self.desplegable_tipo_luz.addItems(["Direccional","Puntual","Foco"])
        layout_tipo_luz.addWidget(self.desplegable_tipo_luz)



        self.grupo_propiedades_luz =  QGroupBox("Posición")
        layout_propiedades = QHBoxLayout(self.grupo_propiedades_luz)
        layout_propiedades.setSpacing(0)


        layout_propiedades.addWidget(QLabel("X:"))
        self.spin_trans_x = QDoubleSpinBox()
        self.spin_trans_x.setMaximumWidth(75)
        self.spin_trans_x.setRange(-200, 200)
        self.spin_trans_x.setSuffix(" u")
        self.spin_trans_x.setSingleStep(1.0)
        layout_propiedades.addWidget(self.spin_trans_x)

        # EJE Y
        layout_propiedades.addWidget(QLabel("Y:"))
        self.spin_trans_y = QDoubleSpinBox()
        self.spin_trans_y.setMaximumWidth(75)
        self.spin_trans_y.setRange(-200, 200)
        self.spin_trans_y.setSuffix(" u")
        self.spin_trans_y.setSingleStep(1.0)
        layout_propiedades.addWidget(self.spin_trans_y)

        # EJE z
        layout_propiedades.addWidget(QLabel("Z:"))
        self.spin_trans_z = QDoubleSpinBox()
        self.spin_trans_z.setMaximumWidth(75)
        self.spin_trans_z.setRange(-200, 200)
        self.spin_trans_z.setSuffix(" u")
        self.spin_trans_z.setSingleStep(1.0)
        layout_propiedades.addWidget(self.spin_trans_z)

        grupo_intensidad = QGroupBox("Intensidad de Luz")
        layout_intensidad = QGridLayout(grupo_intensidad)
        self.slider_intensidad = QSlider(Qt.Horizontal)
        self.slider_intensidad.setRange(0, 100)
        self.slider_intensidad.setValue(1)
        layout_intensidad.addWidget(self.slider_intensidad)

        self.grupo_color = QGroupBox("Color")
        self.layout_color = QGridLayout(self.grupo_color)
        self.btn_color = QPushButton()
        self.btn_color.setFixedHeight(25)
        self.layout_color.addWidget(self.btn_color)

        self.layout_interno.addWidget(self.grupo_tipo_luz)
        self.layout_interno.addWidget(self.grupo_propiedades_luz)
        self.layout_interno.addWidget(grupo_intensidad)
        self.layout_interno.addWidget(self.grupo_color)
        self.area_scroll.setWidget(self.contenedor_interno)
        self.layout_principal.addWidget(self.area_scroll)

        self.spin_trans_x.valueChanged.connect(self.actualizar_posicion_luz)
        self.spin_trans_y.valueChanged.connect(self.actualizar_posicion_luz)
        self.spin_trans_z.valueChanged.connect(self.actualizar_posicion_luz)

        self.slider_intensidad.valueChanged.connect(self.actualizar_intensidad)
        self.btn_color.clicked.connect(self.abrir_selector_color)
        self.desplegable_tipo_luz.currentTextChanged.connect(self.on_tipo_luz_cambiado)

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

            self.desplegable_tipo_luz.blockSignals(True)
            if objeto_activo.tipo_luz == 1:
                self.desplegable_tipo_luz.setCurrentText("Puntual")
            elif objeto_activo.tipo_luz == 2:
                self.desplegable_tipo_luz.setCurrentText("Foco")
            elif objeto_activo.tipo_luz == 3:
                self.desplegable_tipo_luz.setCurrentText("Direccional")
            self.desplegable_tipo_luz.blockSignals(False)

            color_luz = objeto_activo.color

            r = int(color_luz[0]*255)
            g = int (color_luz[1]*255)
            b = int (color_luz[2]*255)

            self.btn_color.setStyleSheet(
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

            self.btn_color.setStyleSheet(f"background-color: {color_seleccionado.name()}; border: 1px solid #3d3d3d;")


    def on_tipo_luz_cambiado(self,texto_seleccionado):
        tipo_texto = texto_seleccionado.lower()
        indice_selecionado = None

        for idx, luz in enumerate(self.ventana_3d.luces_escena):
            if luz.nombre == self.ventana_3d.objeto_activo.nombre:
                indice_selecionado = idx
                break
        if indice_selecionado is not None:
            luz_antigua = self.ventana_3d.luces_escena[indice_selecionado]
            if tipo_texto == "foco":
                if luz_antigua.tipo_luz != 2:
                    nueva_luz_foco = LuzFoco(luz_antigua.nombre)
                    nueva_luz_foco.posicion = luz_antigua.posicion
                    nueva_luz_foco.intensidad = luz_antigua.intensidad
                    nueva_luz_foco.color = luz_antigua.color

                    if hasattr(luz_antigua,"direccion"):
                        nueva_luz_foco.direccion = luz_antigua.direccion
                    if hasattr(luz_antigua,"rotacion"):
                        nueva_luz_foco.rotacion = luz_antigua.rotacion

                    self.ventana_3d.luces_escena[indice_selecionado] = nueva_luz_foco
                    self.ventana_3d.objeto_activo = nueva_luz_foco
                    nueva_luz_foco.crear_mat_luz()
            elif tipo_texto == "puntual":
                if luz_antigua.tipo_luz != 1:

                    nueva_puntual = LuzPuntual(luz_antigua.nombre)
                    nueva_puntual.posicion = luz_antigua.posicion
                    nueva_puntual.intensidad = luz_antigua.intensidad
                    nueva_puntual.color = luz_antigua.color

                    self.ventana_3d.luces_escena[indice_selecionado] = nueva_puntual
                    self.ventana_3d.objeto_activo = nueva_puntual
            elif tipo_texto == "direccional":
                if luz_antigua.tipo_luz != 3:
                    nueva_direccional = LuzDireccional(luz_antigua.nombre)
                    nueva_direccional.posicion = luz_antigua.posicion
                    nueva_direccional.intensidad = luz_antigua.intensidad
                    nueva_direccional.color = luz_antigua.color
                    nueva_direccional.crear_mat_luz()

                    if hasattr(luz_antigua,"direccion"):
                        nueva_direccional.direccion = luz_antigua.direccion
                    if hasattr(luz_antigua,"rotacion"):
                        nueva_direccional.rotacion = luz_antigua.rotacion
                    self.ventana_3d.luces_escena[indice_selecionado] = nueva_direccional
                    self.ventana_3d.objeto_activo = nueva_direccional
        self.luz_seleccionada_signal.emit(self.ventana_3d.objeto_activo.tipo)




class PanelLuzPuntual(PanelLucesBase):
    def __init__(self,ventana_3d):
        super().__init__(ventana_3d)

class PanelLuzFoco(PanelLucesBase):
    def __init__(self,ventana_3d):
        super().__init__(ventana_3d)

        self.grupo_propiedades_foco =QGroupBox("foco")
        self.layout_propiedades_foco = QVBoxLayout(self.grupo_propiedades_foco)
        self.layout_propiedades_foco.setSpacing(0)
        self.layout_propiedades_foco.setAlignment(Qt.AlignLeft)

        self.lbl_radio_exterior = QLabel("Angulo:")
        self.radio_exterior_foco = QSlider(Qt.Horizontal)
        self.radio_exterior_foco.setSingleStep(1)
        self.radio_exterior_foco.setRange(0, 100)
        self.layout_propiedades_foco.addWidget(self.lbl_radio_exterior)
        self.layout_propiedades_foco.addWidget(self.radio_exterior_foco)

        self.lbl_radio_interior = QLabel("Dureza:")
        self.radio_interior_foco = QSlider(Qt.Horizontal)
        self.radio_interior_foco.setSingleStep(1)
        self.radio_interior_foco.setRange(0,100)
        self.layout_propiedades_foco.addWidget(self.lbl_radio_interior)
        self.layout_propiedades_foco.addWidget(self.radio_interior_foco)

        self.grupo_orientacion_foco = QGroupBox("Orientacion")
        self.layout_orientacion_foco = QHBoxLayout(self.grupo_orientacion_foco)
        self.layout_orientacion_foco.setSpacing(0)
        self.lbl_angulo_x = QLabel("X:")
        self.orientacion_x = QDoubleSpinBox()
        self.orientacion_x.setFixedWidth(75)
        self.orientacion_x.setSingleStep(0.5)
        self.orientacion_x.setRange(-360,360)
        self.layout_orientacion_foco.addWidget(self.lbl_angulo_x)
        self.layout_orientacion_foco.addWidget(self.orientacion_x)

        self.lbl_angulo_y = QLabel("Y:")
        self.orientacion_y = QDoubleSpinBox()
        self.orientacion_y.setFixedWidth(75)
        self.orientacion_y.setSingleStep(0.5)
        self.orientacion_y.setRange(-360,360)
        self.layout_orientacion_foco.addWidget(self.lbl_angulo_y)
        self.layout_orientacion_foco.addWidget(self.orientacion_y)

        self.lbl_angulo_z = QLabel("Z:")
        self.orientacion_z = QDoubleSpinBox()
        self.orientacion_z.setFixedWidth(75)
        self.orientacion_z.setSingleStep(0.5)
        self.orientacion_z.setRange(-360, 360)
        self.layout_orientacion_foco.addWidget(self.lbl_angulo_z)
        self.layout_orientacion_foco.addWidget(self.orientacion_z)


        self.layout_interno.addWidget(self.grupo_propiedades_foco)
        self.layout_interno.addWidget(self.grupo_orientacion_foco)

        self.radio_interior_foco.valueChanged.connect(self.cambiar_radio)
        self.radio_exterior_foco.valueChanged.connect(self.cambiar_radio)
        self.orientacion_x.valueChanged.connect(self.cambiar_orientacion)
        self.orientacion_y.valueChanged.connect(self.cambiar_orientacion)
        self.orientacion_z.valueChanged.connect(self.cambiar_orientacion)

    def actualizar_interfaz_foco(self):
        self.radio_exterior_foco.blockSignals(True)
        self.radio_interior_foco.blockSignals(True)
        self.radio_exterior_foco.setValue(self.ventana_3d.objeto_activo.corte_externo)
        self.radio_interior_foco.setValue(self.ventana_3d.objeto_activo.corte_interno*100)
        self.radio_interior_foco.blockSignals(False)
        self.radio_exterior_foco.blockSignals(False)
        self.orientacion_x.blockSignals(True)
        self.orientacion_y.blockSignals(True)
        self.orientacion_z.blockSignals(True)
        self.orientacion_x.setValue(self.ventana_3d.objeto_activo.rotacion[0])
        self.orientacion_y.setValue(self.ventana_3d.objeto_activo.rotacion[2])
        self.orientacion_z.setValue(self.ventana_3d.objeto_activo.rotacion[1])
        self.orientacion_y.blockSignals(False)
        self.orientacion_x.blockSignals(False)
        self.orientacion_z.blockSignals(False)


    def cambiar_radio(self):
        nuevo_radio_interior = self.radio_interior_foco.value()/100.0
        nuevo_radio_exterior = self.radio_exterior_foco.value()*1.0
        self.ventana_3d.objeto_activo.corte_interno = nuevo_radio_interior
        self.ventana_3d.objeto_activo.corte_externo =nuevo_radio_exterior

    def cambiar_orientacion(self):
        rotacion_x = self.orientacion_x.value()
        rotacion_y = self.orientacion_y.value()
        rotacion_z = self.orientacion_z.value()

        objeto = self.ventana_3d.objeto_activo
        objeto.rotacion[0] = rotacion_x
        objeto.rotacion[1] = rotacion_z
        objeto.rotacion[2] = rotacion_y

        objeto.actualizar_direccion()


class PanelLuzDireccional(PanelLucesBase):
    def __init__(self, ventana_3d):
        super(PanelLuzDireccional, self).__init__(ventana_3d)

        self.grupo_orientacion_direccional = QGroupBox("Orientacion")
        self.layout_orientacion_direccional = QHBoxLayout(self.grupo_orientacion_direccional)
        self.layout_orientacion_direccional.setSpacing(0)
        self.lbl_angulo_x = QLabel("X:")
        self.orientacion_x = QDoubleSpinBox()
        self.orientacion_x.setFixedWidth(75)
        self.orientacion_x.setSingleStep(0.5)
        self.orientacion_x.setRange(-360, 360)
        self.layout_orientacion_direccional.addWidget(self.lbl_angulo_x)
        self.layout_orientacion_direccional.addWidget(self.orientacion_x)

        self.lbl_angulo_y = QLabel("Y:")
        self.orientacion_y = QDoubleSpinBox()
        self.orientacion_y.setFixedWidth(75)
        self.orientacion_y.setSingleStep(0.5)
        self.orientacion_y.setRange(-360, 360)
        self.layout_orientacion_direccional.addWidget(self.lbl_angulo_y)
        self.layout_orientacion_direccional.addWidget(self.orientacion_y)

        self.lbl_angulo_z = QLabel("Z:")
        self.orientacion_z = QDoubleSpinBox()
        self.orientacion_z.setFixedWidth(75)
        self.orientacion_z.setSingleStep(0.5)
        self.orientacion_z.setRange(-360, 360)
        self.layout_orientacion_direccional.addWidget(self.lbl_angulo_z)
        self.layout_orientacion_direccional.addWidget(self.orientacion_z)

        self.layout_interno.addWidget(self.grupo_orientacion_direccional)

        self.orientacion_x.valueChanged.connect(self.cambiar_orientacion)
        self.orientacion_y.valueChanged.connect(self.cambiar_orientacion)
        self.orientacion_z.valueChanged.connect(self.cambiar_orientacion)

    def actualizar_interfaz_direccional(self):
        self.orientacion_x.blockSignals(True)
        self.orientacion_y.blockSignals(True)
        self.orientacion_z.blockSignals(True)
        self.orientacion_x.setValue(self.ventana_3d.objeto_activo.rotacion[0])
        self.orientacion_y.setValue(self.ventana_3d.objeto_activo.rotacion[2])
        self.orientacion_z.setValue(self.ventana_3d.objeto_activo.rotacion[1])
        self.orientacion_x.blockSignals(False)
        self.orientacion_y.blockSignals(False)
        self.orientacion_z.blockSignals(False)

    def cambiar_orientacion(self):
        rotacion_x = self.orientacion_x.value()
        rotacion_y = self.orientacion_y.value()
        rotacion_z = self.orientacion_z.value()

        objeto = self.ventana_3d.objeto_activo
        objeto.rotacion[0] = rotacion_x
        objeto.rotacion[1] = rotacion_z
        objeto.rotacion[2] = rotacion_y

        objeto.actualizar_direccion()




