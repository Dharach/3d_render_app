import os
import numpy as np

from PySide6 import QtCore
from PySide6.QtCore import *
from PySide6.QtWidgets import *

class PanelInspector(QWidget):
    objeto_seleccionado_signal = Signal(str)
    def __init__(self,ventana_3D,parent=None):
        super(PanelInspector,self).__init__(parent)
        self.ventana_3D = ventana_3D

        # Layout vertical principal del panel
        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(15)
        layout_principal.setAlignment(Qt.AlignTop)

        # --- SECCIÓN: GESTIÓN DE ARCHIVOS ---
        grupo_archivos = QGroupBox("Mallas y Escena")
        layout_archivos = QVBoxLayout(grupo_archivos)

        self.cargar_btn = QPushButton("Cargar Objeto (.obj)")
        self.btn_limpiar = QPushButton("Limpiar Escena")
        self.btn_borrar_obj = QPushButton("Borrar Objeto")

        self.lista_objetos = QListWidget()
        self.lista_objetos.setFixedHeight(120)

        layout_archivos.addWidget(self.cargar_btn)
        layout_archivos.addWidget(self.lista_objetos)
        layout_archivos.addWidget(self.btn_borrar_obj)
        layout_archivos.addWidget(self.btn_limpiar)
        layout_principal.addWidget(grupo_archivos)

        #Transformaciones

        grupo_transform = QGroupBox("Transformación (Objetivo Activo)")
        layout_grid = QGridLayout(grupo_transform)
        layout_grid.setSpacing(8)

        #Campos de texto para rotacion
        #EJE X
        layout_grid.addWidget(QLabel("Rotación X:"), 0, 0)
        self.spin_rot_x = QDoubleSpinBox()
        self.spin_rot_x.setRange(-360,360)
        self.spin_rot_x.setSuffix(" º")
        self.spin_rot_x.setSingleStep(5.0)
        layout_grid.addWidget(self.spin_rot_x, 0, 1)

        #EJE Y
        layout_grid.addWidget(QLabel("Rotación Y:"), 1, 0)
        self.spin_rot_y = QDoubleSpinBox()
        self.spin_rot_y.setRange(-360.0, 360.0)
        self.spin_rot_y.setSuffix(" °")
        self.spin_rot_y.setSingleStep(5.0)
        layout_grid.addWidget(self.spin_rot_y, 1, 1)

        #EJE Z
        layout_grid.addWidget(QLabel("Rotación Z:"), 2, 0)
        self.spin_rot_z = QDoubleSpinBox()
        self.spin_rot_z.setRange(-360.0, 360.0)
        self.spin_rot_z.setSuffix(" °")
        self.spin_rot_z.setSingleStep(5.0)
        layout_grid.addWidget(self.spin_rot_z, 2, 1)

        #Traslacion
        #Eje X
        layout_grid.addWidget(QLabel("Traslacion X:"), 3, 0)
        self.spin_trans_x = QDoubleSpinBox()
        self.spin_trans_x.setRange(-200, 200)
        self.spin_trans_x.setSuffix(" u")
        self.spin_trans_x.setSingleStep(1.0)
        layout_grid.addWidget(self.spin_trans_x, 3, 1)

        #EJE Y
        layout_grid.addWidget(QLabel("Traslacion Y:"), 4, 0)
        self.spin_trans_y = QDoubleSpinBox()
        self.spin_trans_y.setRange(-200, 200)
        self.spin_trans_y.setSuffix(" u")
        self.spin_trans_y.setSingleStep(1.0)
        layout_grid.addWidget(self.spin_trans_y, 4, 1)

        #EJE z
        layout_grid.addWidget(QLabel("Traslacion Z:"), 5, 0)
        self.spin_trans_z = QDoubleSpinBox()
        self.spin_trans_z.setRange(-200, 200)
        self.spin_trans_z.setSuffix(" u")
        self.spin_trans_z.setSingleStep(1.0)
        layout_grid.addWidget(self.spin_trans_z, 5, 1)

        #Escala
        #EJE X
        layout_grid.addWidget(QLabel("Escala X:"), 6, 0)
        self.spin_esc_x = QDoubleSpinBox()
        self.spin_esc_x.setRange(-200, 200)
        self.spin_esc_x.setValue(1.0)
        self.spin_esc_x.setSuffix(" ")
        self.spin_esc_x.setSingleStep(1.0)
        layout_grid.addWidget(self.spin_esc_x, 6, 1)

        #EJE Y
        layout_grid.addWidget(QLabel("Escala Y:"), 7, 0)
        self.spin_esc_y = QDoubleSpinBox()
        self.spin_esc_y.setRange(-200, 200)
        self.spin_esc_y.setValue(1.0)
        self.spin_esc_y.setSuffix(" ")
        self.spin_esc_y.setSingleStep(1.0)
        layout_grid.addWidget(self.spin_esc_y, 7, 1)

        #EJE Z
        layout_grid.addWidget(QLabel("Escala Z:"), 8, 0)
        self.spin_esc_z = QDoubleSpinBox()
        self.spin_esc_z.setRange(-200, 200)
        self.spin_esc_z.setValue(1.0)
        self.spin_esc_z.setSuffix(" ")
        self.spin_esc_z.setSingleStep(1.0)
        layout_grid.addWidget(self.spin_esc_z, 8, 1)

        layout_principal.addWidget(grupo_transform)

        grupo_transform.setEnabled(False)
        self.grupo_transform = grupo_transform




        # Conexiones de señales
        self.cargar_btn.clicked.connect(self.abrir_explorador)
        self.btn_limpiar.clicked.connect(self.limpiar_viewport)
        self.btn_borrar_obj.clicked.connect(self.borrar_obj)


        self.lista_objetos.currentRowChanged.connect(self.cambiar_objeto_seleccionado)

        self.spin_rot_x.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_rot_y.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_rot_z.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_trans_x.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_trans_y.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_trans_z.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_esc_x.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_esc_y.valueChanged.connect(self.actualizar_transformacion_objeto)
        self.spin_esc_z.valueChanged.connect(self.actualizar_transformacion_objeto)

    @Slot(str)
    def seleccionar_item(self,nombre):
        items = self.lista_objetos.findItems(nombre, Qt.MatchExactly)
        if items:
            item = items[0]
            self.lista_objetos.setCurrentItem(item)


    def abrir_explorador(self):

        ruta_archivo, _ =QFileDialog.getOpenFileName(
            self,
            "Open File",
            "",
            "Archivos de malla (*.obj)"
        )
        if ruta_archivo:
            import os
            nombre_objeto = os.path.splitext(os.path.basename(ruta_archivo))[0]

            contador = 1
            nombre_unico = nombre_objeto
            for entidad in self.ventana_3D.escena:

                while nombre_unico == entidad.nombre:
                    nombre_unico = f"{nombre_objeto}_{contador}"
                    contador += 1

            print(f"Cargado en VRAM con el ID: {nombre_unico}")

            nuevo_elemento_dic = self.ventana_3D.cargar_modelo_obj(ruta_archivo,nombre_objeto,nombre_unico)
            nuevo_elemento_dic.ruta = ruta_archivo

            nuevo_elemento_escena = nuevo_elemento_dic
            self.ventana_3D.escena.append(nuevo_elemento_escena)
            item = QListWidgetItem(nombre_unico)
            item.setFlags(item.flags()|Qt.ItemIsEditable)
            self.lista_objetos.addItem(item)
            self.lista_objetos.setCurrentRow(self.lista_objetos.count() - 1)

    def cambiar_objeto_seleccionado(self,fila_seleccionada):

        if fila_seleccionada == -1:
            self.grupo_transform.setEnabled(False)
            return
        self.grupo_transform.setEnabled(True)

        objeto_activo = self.ventana_3D.escena[fila_seleccionada]
        self.ventana_3D.objeto_activo = objeto_activo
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
        self.objeto_seleccionado_signal.emit(objeto_activo.nombre)

        self.lista_objetos.itemChanged.connect(self.actualizar_nombre_objeto)

    def limpiar_viewport(self):
        for nombre_modelo, vao in self.ventana_3D.modelos.items():
            if vao is not None:
                # vao.release() destruye el VertexArray y sus buffers asociados en ModernGL
                vao['vao'].release()

        self.ventana_3D.escena.clear()
        self.ventana_3D.modelos.clear()
        self.lista_objetos.clear()

        self.spin_rot_x.setValue(0.0)
        self.spin_rot_y.setValue(0.0)
        self.spin_rot_z.setValue(0.0)

        print(self.ventana_3D.modelos)

    def borrar_obj (self):
        fila_activa = self.lista_objetos.currentRow()
        if fila_activa == -1:
            return
        objeto_a_borrar = self.ventana_3D.escena.pop(fila_activa)
        nombre_modelo = objeto_a_borrar.nombre
        todavia_se_usa = any(entidad.nombre_geo == objeto_a_borrar.nombre_geo for entidad in self.ventana_3D.escena)

        if not todavia_se_usa:
            objeto = self.ventana_3D.modelos.pop(objeto_a_borrar.nombre_geo,None)
            if objeto is not None:
                objeto['vao'].release()

        item_eliminado = self.lista_objetos.takeItem(fila_activa)
        del item_eliminado
        self.ventana_3D.objeto_activo = None

    def actualizar_transformacion_objeto(self):

        fila_activa = self.lista_objetos.currentRow()

        if fila_activa == -1:
            return


        objeto_activo = self.ventana_3D.escena[fila_activa]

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

    def actualizar_nombre_objeto(self,item):
        fila = self.lista_objetos.row(item)
        if fila != -1:
            nombre = item.text()
            self.ventana_3D.escena[fila].nombre = nombre
