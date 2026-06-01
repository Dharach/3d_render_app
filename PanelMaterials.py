from PySide6.QtCore import *
from PySide6.QtWidgets import *
from PySide6.QtGui import *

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

        self.contenedor_materiales =QStackedWidget(self)
        panel_vacio = QLabel("Seleccionar Material")


        #Scroll Propiedades material
        area_scroll = QScrollArea()
        area_scroll.setWidgetResizable(True)
        area_scroll.setFrameShape(QFrame.NoFrame)
        area_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        area_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        contenedor_interno = QWidget()
        layout_interno = QVBoxLayout(contenedor_interno)
        layout_interno.setContentsMargins(0,0,0,0)
        layout_interno.setSpacing(15)
        layout_interno.setAlignment(Qt.AlignTop)

        grupo_albedo = QGroupBox("Albedo")
        grid_albedo = QGridLayout(grupo_albedo)
        grid_albedo.setAlignment(Qt.AlignLeft)
        grid_albedo.setSpacing(8)

        self.btn_cargar_albedo = QPushButton()
        self.btn_cargar_albedo.setStyleSheet("")
        self.btn_cargar_albedo.setFixedHeight(50)
        self.btn_cargar_albedo.setFixedWidth(50)
        grid_albedo.addWidget(self.btn_cargar_albedo,0,0)

        grupo_normal = QGroupBox("Normal")
        grid_normal = QGridLayout(grupo_normal)
        grid_normal.setAlignment(Qt.AlignLeft)
        grid_normal.setSpacing(8)

        self.btn_cargar_normal = QPushButton()
        self.btn_cargar_normal.setFixedWidth(50)
        self.btn_cargar_normal.setFixedHeight(50)
        grid_normal.addWidget(self.btn_cargar_normal, 0, 0)

        #Deslizado metallic
        grupo_metallic = QGroupBox("Metallic")
        grid_metallic = QGridLayout(grupo_metallic)
        grid_metallic.setAlignment(Qt.AlignLeft)
        grid_metallic.setSpacing(8)

        self.btn_cargar_metallic = QPushButton()
        self.btn_cargar_metallic.setFixedWidth(50)
        self.btn_cargar_metallic.setFixedHeight(50)
        self.slider_metallic = QSlider(Qt.Horizontal)
        self.lbl_metallic = QLabel("")
        self.slider_metallic.setRange(0,100)
        self.slider_metallic.setValue(0)
        self.slider_metallic.setEnabled(False)

        grid_metallic.addWidget(self.btn_cargar_metallic,0,0)
        grid_metallic.addWidget(self.slider_metallic,1,0)
        grid_metallic.addWidget(self.lbl_metallic,2,0)

        grupo_roughness = QGroupBox("Roughness")
        grid_roughness = QGridLayout(grupo_roughness)
        grid_roughness.setAlignment(Qt.AlignLeft)
        grid_roughness.setSpacing(8)


        self.btn_cargar_roughness = QPushButton()
        self.btn_cargar_roughness.setFixedWidth(50)
        self.btn_cargar_roughness.setFixedHeight(50)
        self.lbl_roughness = QLabel("")
        self.slider_roughnes = QSlider(Qt.Horizontal)
        self.slider_roughnes.setRange(0,100)
        self.slider_roughnes.setValue(50)

        grid_roughness.addWidget(self.btn_cargar_roughness,0,0)
        grid_roughness.addWidget(self.slider_roughnes,1,0)
        grid_roughness.addWidget(self.lbl_roughness,2,0)


        layout_interno.addWidget(grupo_albedo)
        layout_interno.addWidget(grupo_normal)
        layout_interno.addWidget(grupo_metallic)
        layout_interno.addWidget(grupo_roughness)
        area_scroll.setWidget(contenedor_interno)
        self.contenedor_materiales.addWidget(panel_vacio)
        self.contenedor_materiales.addWidget(area_scroll)
        self.contenedor_materiales.setCurrentIndex(0)
        layout_principal.addWidget(grupo_materials)
        layout_principal.addWidget(self.contenedor_materiales)

        self.btn_crear_material.clicked.connect(self.crear_material)
        self.btn_aplicar_material.clicked.connect(self.asignar_materia_objeto)
        self.lista_materials.currentItemChanged.connect(self.seleccionar_material)
        self.btn_cargar_albedo.clicked.connect(self.abrir_cargar_albedo)
        self.lista_materials.itemChanged.connect(self.actualizar_nombre_objeto)
        self.btn_cargar_normal.clicked.connect(self.abrir_cargar_normal)

        self.slider_roughnes.valueChanged.connect(self.actualizar_roughness)
        self.btn_cargar_roughness.clicked.connect(self.abrir_cargar_roughness)
        self.slider_metallic.valueChanged.connect(self.actualizar_metallic)
        self.btn_cargar_metallic.clicked.connect(self.abrir_cargar_metallic)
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
        self.venana_3d.material_activo = nombre_material_unico
        self.venana_3d.materiales[nombre_material_unico] = material
        item = QListWidgetItem(nombre_material_unico)
        item.setFlags(item.flags()|Qt.ItemIsEditable)
        self.lista_materials.addItem(item)
        self.lista_materials.setCurrentRow(self.lista_materials.count()-1)

        self.slider_metallic.setEnabled(True)

        print(f"material creado como {nombre_material_unico}")

        self.btn_aplicar_material.setEnabled(True)
        self.actualizar_contendor()

    def seleccionar_material(self,current):

        if current:
            nombre =current.text()
            material_activo = self.venana_3d.materiales[nombre]

            if material_activo.tiene_albedo and material_activo.ruta_albedo:
                ruta_estilo = material_activo.ruta_albedo.replace("\\","/")
                self.btn_cargar_albedo.setStyleSheet(f"""
                        QPushButton {{
                            background-image: url("{ruta_estilo}");
                            background-position: center;
                            background-repeat: no-repeat;
                            background-size: cover;
                            border: 1px solid #3d3d3d;
                            border-radius: 4px;
                        }}
                    """)
            else:
                self.btn_cargar_albedo.setStyleSheet("")

            if material_activo.tiene_normal and material_activo.ruta_normal:
                ruta_estilo = material_activo.ruta_normal.replace("\\", "/")
                self.btn_cargar_normal.setStyleSheet(f"""
                                        QPushButton {{
                                            background-image: url("{ruta_estilo}");
                                            background-position: center;
                                            background-repeat: no-repeat;
                                            background-size: cover;
                                            border: 1px solid #3d3d3d;
                                            border-radius: 4px;
                                        }}
                                    """)
            else:
                self.btn_cargar_normal.setStyleSheet("")

            if material_activo.tiene_mapa_metallic and material_activo.ruta_mapa_metallic:
                ruta_estilo = material_activo.ruta_mapa_metallic.replace("\\", "/")
                self.btn_cargar_metallic.setStyleSheet(f"""
                                                        QPushButton {{
                                                            background-image: url("{ruta_estilo}");
                                                            background-position: center;
                                                            background-repeat: no-repeat;
                                                            background-size: cover;
                                                            border: 1px solid #3d3d3d;
                                                            border-radius: 4px;
                                                        }}
                                                    """)
            else:
                self.btn_cargar_metallic.setStyleSheet("")

            if material_activo.tiene_mapa_roughness and material_activo.ruta_mapa_roughness:
                ruta_estilo = material_activo.ruta_mapa_roughness.replace("\\", "/")
                self.btn_cargar_roughness.setStyleSheet(f"""
                                                        QPushButton {{
                                                            background-image: url("{ruta_estilo}");
                                                            background-position: center;
                                                            background-repeat: no-repeat;
                                                            background-size: cover;
                                                            border: 1px solid #3d3d3d;
                                                            border-radius: 4px;
                                                        }}
                                                    """)
            else:
                self.btn_cargar_roughness.setStyleSheet("")

            self.venana_3d.material_activo = nombre
            print (f"material activo {nombre}")
            self.slider_metallic.setEnabled(True)

            self.slider_metallic.blockSignals(True)
            self.lbl_metallic.blockSignals(True)
            self.slider_metallic.setValue(self.venana_3d.materiales[nombre].metallic*100)
            self.lbl_metallic.setText(f"Metallic = {self.venana_3d.materiales[nombre].metallic:.2f}")

            self.slider_metallic.blockSignals(False)
            self.lbl_metallic.blockSignals(False)

            self.slider_roughnes.blockSignals(True)
            self.lbl_roughness.blockSignals(True)

            self.slider_roughnes.setValue(self.venana_3d.materiales[nombre].roughness*100)
            self.lbl_roughness.setText(f"Roughness = {self.venana_3d.materiales[nombre].roughness:.2f}")

            self.slider_roughnes.blockSignals(False)
            self.lbl_roughness.blockSignals(False)

            self.actualizar_contendor()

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


                ruta_estilo = ruta_archivo.replace("\\","/")

                self.btn_cargar_albedo.setStyleSheet(f"""
                            QPushButton {{
                                background-image: url("{ruta_estilo}");
                                background-position: center;
                                background-repeat: no-repeat;
                                background-size: cover;
                                border: 1px solid #3d3d3d;
                                border-radius: 4px;
                                
                            }}
                        """)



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

                ruta_estilo = ruta_archivo.replace("\\","/")
                self.btn_cargar_normal.setStyleSheet(f"""
                    QPushButton {{
                        background-image: url("{ruta_estilo}");
                        background-position: center;
                        background-repeat: no-repeat;
                        background-size: cover;
                        border: 1px solid #3d3d3d;
                        border-radius: 4px; 
                        
                    }}
                """)

    def abrir_cargar_metallic (self):
        if self.venana_3d.materiales:
            ruta_archivo , _ =QFileDialog.getOpenFileName(
                self,
                "Open File",
                ""
            )
            if ruta_archivo:
                nuevo_metallic = self.venana_3d.cargar_texturas(ruta_archivo,es_normal=False)
                material_activo = self.venana_3d.materiales[self.venana_3d.material_activo]
                material_activo.mapa_metallic = nuevo_metallic
                material_activo.ruta_mapa_metallic = ruta_archivo
                material_activo.tiene_mapa_metallic = True

                ruta_estilo = ruta_archivo.replace("\\", "/")
                self.btn_cargar_metallic.setStyleSheet(f"""
                                   QPushButton {{
                                       background-image: url("{ruta_estilo}");
                                       background-position: center;
                                       background-repeat: no-repeat;
                                       background-size: cover;
                                       border: 1px solid #3d3d3d;
                                       border-radius: 4px; 

                                   }}
                               """)

    def abrir_cargar_roughness(self):
        if self.venana_3d.materiales:
            ruta_archivo , _ =QFileDialog.getOpenFileName(
                self,
                "Open File",
                ""
            )
            if ruta_archivo:
                nuevo_roughness = self.venana_3d.cargar_texturas(ruta_archivo,es_normal=False)
                material_activo = self.venana_3d.materiales[self.venana_3d.material_activo]
                material_activo.mapa_roughness = nuevo_roughness
                material_activo.ruta_mapa_roughness = ruta_archivo
                material_activo.tiene_mapa_roughness = True

                ruta_estilo = ruta_archivo.replace("\\", "/")
                self.btn_cargar_roughness.setStyleSheet(f"""
                                   QPushButton {{
                                       background-image: url("{ruta_estilo}");
                                       background-position: center;
                                       background-repeat: no-repeat;
                                       background-size: cover;
                                       border: 1px solid #3d3d3d;
                                       border-radius: 4px; 

                                   }}
                               """)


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



    def actualizar_metallic (self,valor_entero):
        valor_float = valor_entero/100.0
        self.lbl_metallic.setText(f"Metallic = {valor_float:.2f}")
        material_activo = self.lista_materials.currentItem().text()
        self.venana_3d.materiales[material_activo].metallic = valor_float

    def actualizar_roughness(self,entero):
        valor_float = entero/100.0
        self.lbl_roughness.setText(f"Roughness = {valor_float:.2f}")
        material_activo = self.lista_materials.currentItem().text()
        self.venana_3d.materiales[material_activo].roughness = valor_float


    def actualizar_contendor (self):
        if self.venana_3d.material_activo is None:
            self.contenedor_materiales.setCurrentIndex(0)
        else:
            self.contenedor_materiales.setCurrentIndex(1)

