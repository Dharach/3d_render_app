import numpy as np
from PySide6.QtCore import *
from PySide6.QtWidgets import *
from PanelOutline import PanelOutline
from PanelDatosObjeto import PanelDatosObjeto
from PanelLuces import *
from PanelEntorno import PanelEntorno


class PanelDerecho(QWidget):
    obejto_seleccionado_signal= Signal(str)
    def __init__(self,ventana_3d,parent=None):
        super(PanelDerecho,self).__init__(parent)
        self.ventana_3D = ventana_3d

        self.panel_outline = PanelOutline(self.ventana_3D)
        self.panel_datos_objeto  = PanelDatosObjeto(self.ventana_3D)
        self.panel_luces = PanelLuzPuntual(self.ventana_3D)
        self.panel_foco = PanelLuzFoco(self.ventana_3D)
        self.panel_entorno = PanelEntorno(self.ventana_3D)
        self.panel_direccional = PanelLuzDireccional(self.ventana_3D)

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(10,10,10,10)
        layout_principal.setSpacing(15)
        layout_principal.setAlignment(Qt.AlignTop)

        #Contenedor de capas
        self.contendor_propiedades = QStackedWidget(self)

        self.panel_vacio = QLabel("No hay objeto seleccionado")

        self.contendor_propiedades.addWidget(self.panel_vacio)
        self.contendor_propiedades.addWidget(self.panel_datos_objeto)
        self.contendor_propiedades.addWidget(self.panel_luces)
        self.contendor_propiedades.addWidget(self.panel_foco)
        self.contendor_propiedades.addWidget(self.panel_direccional)
        self.contendor_propiedades.addWidget(self.panel_entorno)

        self.contendor_propiedades.setCurrentIndex(0)

        self.splitter_interno = QSplitter(Qt.Vertical,self)
        self.splitter_interno.setHandleWidth(7)
        self.splitter_interno.setStyleSheet("""
            QSplitter::handle {
                background-color: #3d3d3d; /* Color de la barra */
            }
            QSplitter::handle:hover {
                background-color: #555555; /* Cambia de color cuando pasas el ratón por encima */
            }
        """)
        self.splitter_interno.addWidget(self.panel_outline)
        self.splitter_interno.addWidget(self.contendor_propiedades)
        self.splitter_interno.setSizes([200,200])
        layout_principal.addWidget(self.splitter_interno)


        self.panel_outline.objeto_seleccionado_signal.connect(self.actualizar_contenedor)
        self.panel_luces.luz_seleccionada_signal.connect(self.actualizar_contenedor)
        self.panel_foco.luz_seleccionada_signal.connect(self.actualizar_contenedor)
        self.panel_direccional.luz_seleccionada_signal.connect(self.actualizar_contenedor)

    def actualizar_contenedor(self,tipo):

        if tipo =="None":
            self.contendor_propiedades.setCurrentIndex(0)

            return

        elif tipo == "geo":
            self.contendor_propiedades.setCurrentIndex(1)
            self.panel_datos_objeto.actulizar_interfaz()

        elif tipo == "luz":
            if self.ventana_3D.objeto_activo.tipo_luz == 1:
                print("Venana Puntual")
                self.contendor_propiedades.setCurrentIndex(2)
                self.panel_luces.actualizar_interfaz()
            elif self.ventana_3D.objeto_activo.tipo_luz == 2:
                print("Ventana Foco")
                self.contendor_propiedades.setCurrentIndex(3)
                self.panel_foco.actualizar_interfaz()
                self.panel_foco.actualizar_interfaz_foco()
            elif self.ventana_3D.objeto_activo.tipo_luz == 3:
                self.contendor_propiedades.setCurrentIndex(4)
                self.panel_direccional.actualizar_interfaz()
                self.panel_direccional.actualizar_interfaz_direccional()

        elif tipo == "entorno":
            self.contendor_propiedades.setCurrentIndex(5)
            self.panel_entorno.actualizar_interfaz()




