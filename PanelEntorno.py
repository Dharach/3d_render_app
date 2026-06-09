import os
from PySide6.QtWidgets import *
from PySide6.QtCore import *



class PanelEntorno(QWidget):
    def __init__(self,ventana_3d,parent=None):
        super(PanelEntorno,self).__init__(parent)
        self.ventana_3d = ventana_3d

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0,0,0,0)
        layout_principal.setSpacing(15)
        layout_principal.setAlignment(Qt.AlignTop)

        area_scroll = QScrollArea()
        area_scroll.setWidgetResizable(True)
        area_scroll.setFrameShape(QFrame.NoFrame)
        area_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        area_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)

        contenedor_interno = QWidget()
        layout_interno = QVBoxLayout(contenedor_interno)
        layout_interno.setContentsMargins(0, 0, 0, 0)
        layout_interno.setSpacing(15)
        layout_interno.setAlignment(Qt.AlignTop)


        self.lbl_ruta_hdr =QLabel("Panel Entorno")
        layout_interno.addWidget(self.lbl_ruta_hdr)
        layout_botones = QHBoxLayout()
        layout_botones.setContentsMargins(0,0,0,0)
        layout_botones.setSpacing(15)
        layout_botones.setAlignment(Qt.AlignLeft)

        self.btn_cargar_hdr = QPushButton("Cargar")
        layout_botones.addWidget(self.btn_cargar_hdr)
        self.btn_aplicar_hdr = QPushButton("Aplicar")
        layout_botones.addWidget(self.btn_aplicar_hdr)
        layout_interno.addLayout(layout_botones)

        self.grupo_sky = QGroupBox("Sky")
        self.grid_sky = QVBoxLayout(self.grupo_sky)
        self.grid_sky.setSpacing(8)

        self.lbl_brillo = QLabel("Intensidad")
        self.grid_sky.addWidget(self.lbl_brillo,)
        self.slider_brillo = QSlider(Qt.Horizontal)
        self.slider_brillo.setMinimum(0)
        self.slider_brillo.setMaximum(10000)
        self.slider_brillo.setSingleStep(1)
        self.grid_sky.addWidget(self.slider_brillo,)

        self.layout_rotacion = QHBoxLayout()
        self.layout_rotacion.setContentsMargins(0,0,0,0)
        self.layout_rotacion.setSpacing(8)
        self.layout_rotacion.setAlignment(Qt.AlignLeft)
        self.lbl_rotacion = QLabel("Rotacion:")
        self.layout_rotacion.addWidget(self.lbl_rotacion)

        self.box_rotacion = QDoubleSpinBox()
        self.box_rotacion.setRange(-360.0,360.0)
        self.box_rotacion.setSingleStep(1.0)
        self.box_rotacion.setFixedWidth(75)
        self.layout_rotacion.addWidget(self.box_rotacion)
        self.grid_sky.addLayout(self.layout_rotacion,)


        self.lbl_imagen = QLabel("")
        self.lbl_imagen.setScaledContents(True)
        self.lbl_imagen.setAlignment(Qt.AlignCenter)
        self.lbl_imagen.setStyleSheet("color: #888888; border: none;")
        self.lbl_imagen.setFixedHeight(200)
        self.grid_sky.addWidget(self.lbl_imagen)


        layout_interno.addWidget(self.grupo_sky)
        area_scroll.setWidget(contenedor_interno)
        layout_principal.addWidget(area_scroll)

        self.slider_brillo.valueChanged.connect(self.actualizar_brillo)
        self.btn_aplicar_hdr.clicked.connect(self.actualizar_hdr_actual)
        self.box_rotacion.valueChanged.connect(self.actualizar_rotacion)
        self.btn_cargar_hdr.clicked.connect(self.cambiar_imagen_hdr)

    def actualizar_interfaz(self):
        nombre_objeto = os.path.splitext(os.path.basename(self.ventana_3d.objeto_activo.ruta_hdr))[0]
        self.lbl_ruta_hdr.setText(f"HDR cargado: {nombre_objeto}")
        self.lbl_imagen.blockSignals(True)

        self.lbl_imagen.setPixmap(self.ventana_3d.objeto_activo.imagen_hdr)

        self.lbl_imagen.blockSignals(False)
        self.slider_brillo.blockSignals(True)
        self.slider_brillo.setValue(self.ventana_3d.objeto_activo.brillo)
        self.slider_brillo.blockSignals(False)
        self.box_rotacion.blockSignals(True)
        self.box_rotacion.setValue(self.ventana_3d.objeto_activo.rotacion)
        self.box_rotacion.blockSignals(False)

    def actualizar_brillo(self,entero):
        numero_float = float(entero)/1000.0
        nombre_entorno = self.ventana_3d.objeto_activo.nombre
        self.ventana_3d.entornos[nombre_entorno].brillo = numero_float

    def actualizar_hdr_actual(self):
        self.ventana_3d.objeto_activo.activo = False
        self.ventana_3d.entorno_activo = self.ventana_3d.objeto_activo
        self.ventana_3d.entorno_activo.activo = True
    def actualizar_rotacion(self,valor):
        entorno_seleccionado = self.ventana_3d.objeto_activo.nombre
        self.ventana_3d.entornos[entorno_seleccionado].rotacion = valor


    def cambiar_imagen_hdr(self):
        ruta_hdr, _ = QFileDialog.getOpenFileName(
            self,
            "Open File",
            ""
        )
        entorno_actual = self.ventana_3d.entornos[self.ventana_3d.objeto_activo.nombre]
        print(entorno_actual.nombre)
        self.ventana_3d.cargar_nuevo_entorno(ruta_hdr,entorno_actual)
        self.actualizar_interfaz()
