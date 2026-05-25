from PySide6.QtCore import *
from PySide6.QtWidgets import *

class PanelMaterials(QWidget):

    def __init__(self,ventana_3d,parent=None):
        super().__init__()
        self.venana_3d = ventana_3d

        layout_principal = QVBoxLayout(self)
        layout_principal.setContentsMargins(0,0,0,0)
        layout_principal.setSpacing(15)
        layout_principal.setAlignment(Qt.AlignTop)

        #Ventana con la lista de materiales creados
        grupo_materials = QGroupBox("Materiales")
        layout_materials = QVBoxLayout(grupo_materials)
        layout_materials.setAlignment(Qt.AlignTop)

        self.lista_materials = QListWidget()
        self.lista_materials.setEditTriggers(QAbstractItemView.DoubleClicked)
        self.lista_materials.setFixedHeight(120)




        layout_materials.addWidget(self.lista_materials)

        grid_btns_material = QGridLayout()
        grid_btns_material.setSpacing(8)
        self.btn_crear_material = QPushButton("Crear Material")
        grid_btns_material.addWidget(self.btn_crear_material,0,0)

        self.btn_aplicar_material = QPushButton("Aplicar Material")
        grid_btns_material.addWidget(self.btn_aplicar_material, 1, 0)

        self.btn_aplicar_material.setEnabled(False)

        layout_materials.addLayout(grid_btns_material)



        grupo_mapas = QGroupBox("Mapas")
        layout_mapas = QVBoxLayout(grupo_mapas)
        layout_mapas.setAlignment(Qt.AlignTop)
        grid_mapas = QGridLayout(grupo_mapas)
        grid_mapas.setSpacing(8)

        self.btn_cargar_albedo = QPushButton("Cargar Albedo")
        grid_mapas.addWidget(self.btn_cargar_albedo,0,0)

        self.btn_cargar_normal = QPushButton("Cargar Normal")
        grid_mapas.addWidget(self.btn_cargar_normal, 1, 0)

        layout_mapas.addLayout(grid_mapas)


        layout_principal.addWidget(grupo_materials)
        layout_principal.addWidget(grupo_mapas)




        self.btn_crear_material.clicked.connect(self.crear_material)
        self.btn_aplicar_material.clicked.connect(self.asignar_materia_objeto)
        self.lista_materials.currentItemChanged.connect((self.seleccionar_material))
        self.btn_cargar_albedo.clicked.connect(self.abrir_cargar_albedo)
        self.lista_materials.itemChanged.connect(self.actualizar_nombre_objeto)
        self.btn_cargar_normal.clicked.connect(self.abrir_cargar_normal)
    @Slot(str)
    def resaltar_material(self,nombre_material):
        items = self.lista_materials.findItems(nombre_material,Qt.MatchExactly)

        if items:
            self.lista_materials.blockSignals(True)
            self.lista_materials.setCurrentItem(items[0])
            self.lista_materials.blockSignals(False)


    def crear_material(self):
        nombre_material ="Default"
        contador = 1
        nombre_material_unico = nombre_material
        while nombre_material_unico in self.venana_3d.materiales:
            nombre_material_unico = nombre_material+"_"+str(contador)
            contador += 1

        material =  self.venana_3d.carga_material(nombre_material_unico)
        item = QListWidgetItem(nombre_material_unico)
        item.setFlags(item.flags()|Qt.ItemIsEditable)
        self.lista_materials.addItem(item)
        self.lista_materials.setCurrentRow(self.lista_materials.count()-1)
        self.venana_3d.materiales[nombre_material_unico] = material

        print(f"material creado como {nombre_material_unico}")

        self.btn_aplicar_material.setEnabled(True)

    def seleccionar_material(self,current):

        if current:
            nombre =current.text()
            self.venana_3d.material_activo = nombre
            print (f"material activo {nombre}")

    def asignar_materia_objeto(self):
        if self.venana_3d.objeto_activo != None:
            nombre_material = self.venana_3d.objeto_activo
            current_item = self.lista_materials.currentItem()
            if not current_item:
                print("No hay material seleccionado")
                return
            nombre_material = current_item.text()
            self.venana_3d.asignar_material_a_objeto_activo(nombre_material)

    def abrir_cargar_albedo(self):
        if self.venana_3d.materiales:
            ruta_archivo , _ =QFileDialog.getOpenFileName(
                self,
                "Open File",
                "",
            )

            if ruta_archivo:

                nueva_textura = self.venana_3d.cargar_texturas(ruta_archivo)
                material_activo = self.venana_3d.materiales[self.venana_3d.material_activo]
                material_activo.albedo = nueva_textura
                material_activo.ruta_albedo =ruta_archivo
                material_activo.tiene_albedo = True

    def abrir_cargar_normal(self,):
        if self.venana_3d.materiales:
            ruta_archivo , _ =QFileDialog.getOpenFileName(
                self,
                "Open File",
                ""
            )
            if ruta_archivo:
                nueva_normal = self.venana_3d.cargar_texturas(ruta_archivo,es_normal=True)
                material_activo = self.venana_3d.materiales[self.venana_3d.material_activo]
                material_activo.normal = nueva_normal
                material_activo.ruta_normal = ruta_archivo
                material_activo.tiene_normal = True
                print (f"mapa normal {ruta_archivo} cargadado")

    def actualizar_nombre_objeto(self,item):


        nuevo_nombre = item.text()
        nombre_anterior = self.venana_3d.material_activo

        material = self.venana_3d.materiales.pop(nombre_anterior)
        material.nombre = nuevo_nombre
        self.venana_3d.materiales[nuevo_nombre] = material
        self.venana_3d.material_activo = nuevo_nombre

        for entidad in self.venana_3d.escena:
            if entidad.material == nombre_anterior:
                entidad.material = nuevo_nombre







