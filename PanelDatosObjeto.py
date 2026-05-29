import numpy as np
from PySide6.QtWidgets import *
from PySide6.QtCore import *

class PanelDatosObjeto(QWidget):
    def __init__(self,ventana_3d,parent=None):
        super(PanelDatosObjeto,self).__init__(parent)
        self.ventana_3D = ventana_3d

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(15)
        layout_principal.setAlignment(Qt.AlignTop)

        self.grupo_rotacion = QGroupBox("Rotacion")
        layout_rotacion_grid = QGridLayout(self.grupo_rotacion)
        layout_rotacion_grid.setSpacing(0)

        # EJE X
        layout_rotacion_grid.addWidget(QLabel(" X:"), 0, 0)
        self.spin_rot_x = QDoubleSpinBox()
        self.spin_rot_x.setMaximumWidth(75)
        self.spin_rot_x.setRange(-360, 360)
        self.spin_rot_x.setSuffix(" º")
        #self.spin_rot_x.setSingleStep(5.0)
        layout_rotacion_grid.addWidget(self.spin_rot_x, 0, 1)

        # EJE Y
        layout_rotacion_grid.addWidget(QLabel(" Y:"), 0, 2)
        self.spin_rot_y = QDoubleSpinBox()
        self.spin_rot_y.setMaximumWidth(75)
        self.spin_rot_y.setRange(-360.0, 360.0)
        self.spin_rot_y.setSuffix(" °")
        self.spin_rot_y.setSingleStep(5.0)
        layout_rotacion_grid.addWidget(self.spin_rot_y, 0, 3)

        # EJE Z
        layout_rotacion_grid.addWidget(QLabel("Z:"), 0, 4)
        self.spin_rot_z = QDoubleSpinBox()
        self.spin_rot_z.setMaximumWidth(75)
        self.spin_rot_z.setRange(-360.0, 360.0)
        self.spin_rot_z.setSuffix(" °")
        self.spin_rot_z.setSingleStep(5.0)
        layout_rotacion_grid.addWidget(self.spin_rot_z, 0, 5)

        # Traslacion
        # Eje X
        self.grupo_traslacion = QGroupBox("Traslacion")
        layout_traslacion_grid = QGridLayout(self.grupo_traslacion)
        layout_traslacion_grid.addWidget(QLabel("X:"), 0, 0)
        self.spin_trans_x = QDoubleSpinBox()
        self.spin_trans_x.setMaximumWidth(75)
        self.spin_trans_x.setRange(-200, 200)
        self.spin_trans_x.setSuffix(" u")
        self.spin_trans_x.setSingleStep(1.0)
        layout_traslacion_grid.addWidget(self.spin_trans_x, 0, 1)

        # EJE Y
        layout_traslacion_grid.addWidget(QLabel("Y:"), 0, 2)
        self.spin_trans_y = QDoubleSpinBox()
        self.spin_trans_y.setMaximumWidth(75)
        self.spin_trans_y.setRange(-200, 200)
        self.spin_trans_y.setSuffix(" u")
        self.spin_trans_y.setSingleStep(1.0)
        layout_traslacion_grid.addWidget(self.spin_trans_y, 0, 3)

        # EJE z
        layout_traslacion_grid.addWidget(QLabel("Z:"), 0, 4)
        self.spin_trans_z = QDoubleSpinBox()
        self.spin_trans_z.setMaximumWidth(75)
        self.spin_trans_z.setRange(-200, 200)
        self.spin_trans_z.setSuffix(" u")
        self.spin_trans_z.setSingleStep(1.0)
        layout_traslacion_grid.addWidget(self.spin_trans_z, 0, 5)

        #escala
        self.grupo_escala = QGroupBox("Escala")
        layout_escala_grid = QGridLayout(self.grupo_escala)

        # EJE X
        layout_escala_grid.addWidget(QLabel("X:"), 0, 0)
        self.spin_esc_x = QDoubleSpinBox()
        self.spin_esc_x.setMaximumWidth(75)
        self.spin_esc_x.setRange(-200, 200)
        self.spin_esc_x.setValue(1.0)
        self.spin_esc_x.setSuffix(" ")
        self.spin_esc_x.setSingleStep(1.0)
        layout_escala_grid.addWidget(self.spin_esc_x, 0, 1)

        # EJE Y
        layout_escala_grid.addWidget(QLabel("Y:"), 0, 2)
        self.spin_esc_y = QDoubleSpinBox()
        self.spin_esc_y.setMaximumWidth(75)
        self.spin_esc_y.setRange(-200, 200)
        self.spin_esc_y.setValue(1.0)
        self.spin_esc_y.setSuffix(" ")
        self.spin_esc_y.setSingleStep(1.0)
        layout_escala_grid.addWidget(self.spin_esc_y, 0, 3)

        # EJE Z
        layout_escala_grid.addWidget(QLabel("Z:"), 0, 4)
        self.spin_esc_z = QDoubleSpinBox()
        self.spin_esc_z.setMaximumWidth(75)
        self.spin_esc_z.setRange(-200, 200)
        self.spin_esc_z.setValue(1.0)
        self.spin_esc_z.setSuffix(" ")
        self.spin_esc_z.setSingleStep(1.0)
        layout_escala_grid.addWidget(self.spin_esc_z, 0, 5)

        layout_principal.addWidget(self.grupo_traslacion)
        layout_principal.addWidget(self.grupo_rotacion)
        layout_principal.addWidget(self.grupo_escala)

        self.spin_rot_x.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_rot_y.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_rot_z.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_trans_x.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_trans_y.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_trans_z.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_esc_x.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_esc_y.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_esc_z.valueChanged.connect(self.actualizar_transformacion_objeto)

    def actualizar_transformacion_objeto(self):

        nombre = self.ventana_3D.objeto_activo.nombre

        if nombre == None:
            return

        objeto_activo = None
        for entidad in self.ventana_3D.escena:
            if entidad.nombre == nombre:

                objeto_activo = entidad
                break

        rot_x = self.spin_rot_x.value()
        rot_y = self.spin_rot_y.value()
        rot_z = self.spin_rot_z.value()

        trans_x = self.spin_trans_x.value()
        trans_y = self.spin_trans_y.value()
        trans_z = self.spin_trans_z.value()

        esc_x = self.spin_esc_x.value()
        esc_y = self.spin_esc_y.value()
        esc_z = self.spin_esc_z.value()

        objeto_activo.rotacion = np.array([rot_x, rot_y, rot_z],dtype='f4')
        objeto_activo.posicion = np.array( [trans_x, trans_y, trans_z],dtype='f4')
        objeto_activo.escala = np.array([esc_x, esc_y, esc_z],dtype='f4')


    def actulizar_interfaz (self):
        print ("señal enviada")



        objeto_activo = self.ventana_3D.objeto_activo

        if objeto_activo is not None and objeto_activo.tipo == "geo":

            rot = objeto_activo.rotacion

            self.spin_rot_x.blockSignals(True)
            self.spin_rot_y.blockSignals(True)
            self.spin_rot_z.blockSignals(True)

            self.spin_rot_x.setValue(rot[0])
            self.spin_rot_y.setValue(rot[1])
            self.spin_rot_z.setValue(rot[2])

            self.spin_rot_x.blockSignals(False)
            self.spin_rot_y.blockSignals(False)
            self.spin_rot_z.blockSignals(False)

            self.spin_trans_x.blockSignals(True)
            self.spin_trans_y.blockSignals(True)
            self.spin_trans_z.blockSignals(True)

            self.spin_trans_x.setValue(objeto_activo.posicion[0])
            self.spin_trans_y.setValue(objeto_activo.posicion[1])
            self.spin_trans_z.setValue(objeto_activo.posicion[2])

            self.spin_trans_x.blockSignals(False)
            self.spin_trans_y.blockSignals(False)
            self.spin_trans_z.blockSignals(False)

            self.spin_esc_x.blockSignals(True)
            self.spin_esc_y.blockSignals(True)
            self.spin_esc_z.blockSignals(True)

            self.spin_esc_x.setValue(objeto_activo.escala[0])
            self.spin_esc_y.setValue(objeto_activo.escala[1])
            self.spin_esc_z.setValue(objeto_activo.escala[2])

            self.spin_esc_x.blockSignals(False)
            self.spin_esc_y.blockSignals(False)
            self.spin_esc_z.blockSignals(False)

