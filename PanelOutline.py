import numpy as np
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from Sky import Sky

class PanelOutline(QWidget):
    objeto_seleccionado_signal = Signal(str)

    def __init__(self,ventana_3d,parent=None):
        super(PanelOutline,self).__init__(parent)
        self.ventana_3D = ventana_3d

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(15)
        layout_principal.setAlignment(Qt.AlignTop)



        self.lista_objetos = QListWidget()
        self.lista_objetos.setFixedHeight(120)

        layout_creacion = QGridLayout()
        layout_creacion.setAlignment(Qt.AlignLeft)
        self.btn_crear_luz = QPushButton("Luz")

        layout_creacion.addWidget(self.btn_crear_luz,0,0)

        self.btn_crear_sky = QPushButton("Sky")
        layout_creacion.addWidget(self.btn_crear_sky,0,1)


        layout_botones = QGridLayout()
        self.btn_limpiar = QPushButton("Limpiar Escena")
        self.btn_borrar_obj = QPushButton("Borrar Objeto")

        layout_botones.addWidget(self.btn_limpiar,0,0)
        layout_botones.addWidget(self.btn_borrar_obj,0,1)



        layout_principal.addLayout(layout_creacion)
        layout_principal.addWidget(self.lista_objetos)
        layout_principal.addLayout(layout_botones)




        self.btn_limpiar.clicked.connect(self.limpiar_viewport)
        self.btn_borrar_obj.clicked.connect(self.borrar_obj)
        self.btn_crear_luz.clicked.connect(self.crear_luz)
        self.btn_crear_sky.clicked.connect(self.abrir_cargar_hdr)

        self.lista_objetos.currentRowChanged.connect(self.cambiar_objeto_seleccionado)
        self.lista_objetos.itemChanged.connect(self.actualizar_nombre_objeto)


    @Slot(str)
    def seleccionar_item(self, nombre):
        items = self.lista_objetos.findItems(nombre, Qt.MatchExactly)
        if items:
            item = items[0]
            self.lista_objetos.setCurrentItem(item)


    def abrir_explorador(self):

        ruta_archivo, _ = QFileDialog.getOpenFileName(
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

            nuevo_elemento_dic = self.ventana_3D.cargar_modelo_obj(ruta_archivo, nombre_objeto, nombre_unico)
            nuevo_elemento_dic.ruta = ruta_archivo

            nuevo_elemento_escena = nuevo_elemento_dic
            self.ventana_3D.escena.append(nuevo_elemento_escena)
            self.ventana_3D.objeto_activo = nuevo_elemento_escena
            item = QListWidgetItem(nombre_unico)
            item.setData(Qt.UserRole,nombre_unico)
            item.setData(Qt.UserRole +1,"geo")
            item.setFlags(item.flags() | Qt.ItemIsEditable)
            self.lista_objetos.addItem(item)
            self.lista_objetos.setCurrentRow(self.lista_objetos.count() - 1)

    def cambiar_objeto_seleccionado(self,fila_seleccionada):
        item =self.lista_objetos.item(fila_seleccionada)


        if fila_seleccionada == -1:
            self.objeto_seleccionado_signal.emit("None")
            return
        nombre_objeto = item.data(Qt.UserRole)
        tipo_objeto = item.data(Qt.UserRole +1)


        objeto_activo = None
        if tipo_objeto == "geo":
            for entidad in self.ventana_3D.escena:
                if entidad.nombre == nombre_objeto:
                    objeto_activo = entidad
                    self.ventana_3D.objeto_activo = objeto_activo
                    self.objeto_seleccionado_signal.emit(entidad.tipo)
                    break

        elif tipo_objeto == "luz":
            for luz in self.ventana_3D.luces_escena:
                if luz.nombre == nombre_objeto:
                    objeto_activo = luz
                    self.ventana_3D.objeto_activo = objeto_activo
                    self.objeto_seleccionado_signal.emit(luz.tipo)
                    break

        elif self.ventana_3D.entornos[item.text()].tipo == "entorno":
            objeto_activo = self.ventana_3D.entornos[item.text()]
            self.ventana_3D.objeto_activo = objeto_activo
            self.objeto_seleccionado_signal.emit(objeto_activo.tipo)


    def actualizar_nombre_objeto(self,item):
        fila = self.lista_objetos.row(item)
        if fila != -1:
            tipo = item.data(Qt.UserRole +1)
            nombre = item.data(Qt.UserRole)
            nuevo_nombre = item.text()
            if tipo == "geo":
                for entidad in self.ventana_3D.escena:
                    if entidad.nombre == nombre:
                        entidad.nombre = nuevo_nombre

            elif tipo == "luz":
                for luz in self.ventana_3D.luces_escena:
                    if luz.nombre == nombre:
                        luz.nombre = nuevo_nombre

            elif self.ventana_3D.objeto_activo.tipo == "entorno":
                nuevo_nombre = item.text()
                nombre_anterior = self.ventana_3D.objeto_activo.nombre

                entorno = self.ventana_3D.entornos.pop(nombre_anterior)
                entorno.nombre = nuevo_nombre
                self.ventana_3D.entornos[nuevo_nombre] = entorno



    def borrar_obj(self):
        fila_activa = self.lista_objetos.currentRow()

        if self.ventana_3D.escena and self.ventana_3D.objeto_activo.tipo == "geo":
            nombre_ojeto = self.ventana_3D.objeto_activo.nombre
            self.ventana_3D.objeto_activo = None
            objeto_a_borrar = None
            for e in self.ventana_3D.escena:
                if e.nombre == nombre_ojeto:
                    objeto_a_borrar = e
                    self.ventana_3D.escena.remove(e)
                    break

            todavia_se_usa = any(entidad.nombre_geo == objeto_a_borrar.nombre_geo for entidad in self.ventana_3D.escena)

            if not todavia_se_usa:
                objeto = self.ventana_3D.modelos.pop(objeto_a_borrar.nombre_geo, None)
                if objeto is not None:
                    objeto['vao'].release()


        elif self.ventana_3D.luces_escena and self.ventana_3D.objeto_activo.tipo == "luz":
            nombre_luz = self.ventana_3D.objeto_activo.nombre
            objeto_a_borrar = None
            index = 0
            for l in self.ventana_3D.luces_escena:

                if l.nombre == nombre_luz:
                    self.ventana_3D.luces_escena.remove(l)

                    break
        elif self.ventana_3D.entornos and self.ventana_3D.objeto_activo.tipo == "entorno":
            nombre_entorno = self.ventana_3D.objeto_activo.nombre
            entorno_a_borrar = self.ventana_3D.entornos.pop(nombre_entorno, None)
            if entorno_a_borrar:
                entorno_a_borrar.textura_hdr_2d.release()
                entorno_a_borrar.textura_hdri_cubo.release()
                if self.ventana_3D.entorno_activo is not None and entorno_a_borrar.nombre == self.ventana_3D.entorno_activo.nombre:
                    self.ventana_3D.entorno_activo= None

        item_eliminado = self.lista_objetos.takeItem(fila_activa)
        del item_eliminado




    def limpiar_viewport(self):
        self.ventana_3D.limpiar_escena()

        self.lista_objetos.clear()
        self.objeto_seleccionado_signal.emit(None)

    def crear_luz(self):
        nombre_luz = "luz"
        nombre_luz_unico = nombre_luz
        contador = 1
        for luz in self.ventana_3D.luces_escena:
            while nombre_luz_unico == luz.nombre:
                nombre_luz_unico = f"{nombre_luz}_{contador}"
                contador += 1

        luz =self.ventana_3D.carga_luz(nombre_luz_unico)
        self.ventana_3D.objeto_activo = luz
        item = QListWidgetItem(nombre_luz_unico)
        item.setData(Qt.UserRole,nombre_luz_unico)
        item.setData(Qt.UserRole +1,"luz")
        item.setFlags(item.flags()|Qt.ItemIsEditable)
        self.lista_objetos.addItem(item)
        self.lista_objetos.setCurrentRow(self.lista_objetos.count() - 1)
        self.ventana_3D.luces_escena.append(luz)
        self.objeto_seleccionado_signal.emit(luz.tipo)

    def abrir_cargar_hdr (self):
        ruta_hdr = "assets/hdr/studio_small_02_2k.hdr"
        nombre_entorno = "Sky"
        contador = 1
        nombre_entorno_unico = nombre_entorno
        while nombre_entorno_unico in self.ventana_3D.entornos:
            nombre_entorno_unico = f"{nombre_entorno}_{contador}"
            contador += 1



        nuevo_entorno = Sky(nombre_entorno_unico,None,ruta_hdr)
        self.ventana_3D.cargar_nuevo_entorno(ruta_hdr,nuevo_entorno)
        if self.ventana_3D.entorno_activo is None:
            self.ventana_3D.entorno_activo = nuevo_entorno
            nuevo_entorno.activo = True
        self.ventana_3D.objeto_activo = nuevo_entorno


        self.ventana_3D.entornos[nombre_entorno_unico] = nuevo_entorno
        item = QListWidgetItem(nombre_entorno_unico)
        item.setFlags(item.flags() | Qt.ItemIsEditable)
        self.lista_objetos.addItem(item)
        self.lista_objetos.setCurrentRow(self.lista_objetos.count() - 1)
        self.objeto_seleccionado_signal.emit(nuevo_entorno.tipo)

