import json
from PySide6.QtCore import Qt
from trimesh.path.polygons import identifier

from viewport_app import Viewport
from PanelInspector import PanelInspector
from PanelMaterials import PanelMaterials
from Panel_derecho import PanelDerecho
from PySide6.QtWidgets import *
from PySide6.QtCore import Signal, Slot

class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.ventana_3D = Viewport()
        self.setWindowTitle("Visor 3D")
        self.resize(1000,700)

        #Widgets
        widget_central = QWidget()
        self.setCentralWidget(widget_central)

        self.panel_inspector = PanelInspector(self.ventana_3D)
        self.panel_derecho = PanelDerecho(self.ventana_3D)



        self.contenedor_3D = QWidget.createWindowContainer(self.ventana_3D)


        self.panel_materials = PanelMaterials(self.ventana_3D)

        splitter_princial = QSplitter(Qt.Horizontal)

        #splitter_princial.addWidget(self.panel_inspector)
        splitter_princial.addWidget(self.panel_derecho)
        splitter_princial.addWidget(self.contenedor_3D)
        splitter_princial.addWidget(self.panel_materials)
        splitter_princial.setSizes([100,700,200])
        splitter_princial.setCollapsible(0, False)
        splitter_princial.setCollapsible(2, False)

        layout_horizontal = QHBoxLayout(widget_central)
        layout_horizontal.addWidget(splitter_princial)

        # boton guardar temporal

        self._configurar_menu()

        self.ventana_3D.objeto_seleccionado_signal.connect(self.panel_derecho.panel_outline.seleccionar_item)

        def actualizar_sincronizacion(nombre_objeto):
            self.panel_inspector.seleccionar_item(nombre_objeto)

            for entidad in self.ventana_3D.escena:
                if entidad.nombre == nombre_objeto:
                    if entidad.tiene_material:
                        self.panel_materials.resaltar_material(entidad.material)
                        print("hola")
                        self.ventana_3D.material_activo=entidad.material
                    break

        self.ventana_3D.objeto_seleccionado_signal.connect(actualizar_sincronizacion)
        self.panel_inspector.objeto_seleccionado_signal.connect(actualizar_sincronizacion)
    def guardar_escena(self):
        resultado = QFileDialog.getSaveFileName(
            self,
            "Guardar Escena",
            "",
            "Visor 3D (*.vs3d)"
        )
        ruta_archivo = resultado[0]
        if ruta_archivo:
            datos = {
                "materiales":self.ventana_3D.obtener_datos_materiales(),
                "escena":self.ventana_3D.obtener_datos_escena(),
                "luces":self.ventana_3D.obtener_luces_escena(),
                "entornos":self.ventana_3D.obtener_datos_entorno()
            }
            with open(ruta_archivo,'w') as f:
                json.dump(datos,f)

    def cargar_escena_archivo(self):
        ruta, _ = QFileDialog.getOpenFileName(
            self,
            "Cargar Escena",
            "",
            "Visor 3D (*.vs3d)"
        )
        if ruta:
            with open(ruta,'r') as f:
                data = json.load(f)

                self.ventana_3D.cargar_escena_desde_datos(data)

                self.refrescar_ui()


    def refrescar_ui(self):
        self.panel_derecho.panel_outline.lista_objetos.clear()
        for e in self.ventana_3D.escena:
            item = QListWidgetItem(e.nombre)
            item.setData(Qt.UserRole, e.nombre)
            item.setData(Qt.UserRole + 1, "geo")
            item.setFlags(item.flags()|Qt.ItemIsEditable)
            self.panel_derecho.panel_outline.lista_objetos.addItem(item)

        self.panel_materials.lista_materials.clear()
        for nombre in self.ventana_3D.materiales.keys():
            item = QListWidgetItem(nombre)
            item.setFlags(item.flags()|Qt.ItemIsEditable)
            self.panel_materials.lista_materials.addItem(item)
            if self.ventana_3D.materiales != {}:
                self.panel_materials.btn_aplicar_material.setEnabled(True)

        for l in self.ventana_3D.luces_escena:
            item = QListWidgetItem(l.nombre)
            item.setData(Qt.UserRole,l.nombre)
            item.setData(Qt.UserRole +1,l.tipo)
            item.setFlags(item.flags()|Qt.ItemIsEditable)
            self.panel_derecho.panel_outline.lista_objetos.addItem(item)

        for nombre in self.ventana_3D.entornos.keys():
            item = QListWidgetItem(nombre)
            item.setFlags(item.flags() | Qt.ItemIsEditable)
            self.panel_derecho.panel_outline.lista_objetos.addItem(item)


    def _configurar_menu(self):
        barra = self.menuBar()
        menu_archivo = barra.addMenu("Archivo")

        accion_guardar = menu_archivo.addAction("Guardar")
        accion_guardar.setShortcut("Ctrl+S")
        accion_guardar.triggered.connect(self.guardar_escena)

        accion_cargar = menu_archivo.addAction("Cargar")
        accion_cargar.setShortcut("Ctrl+O")
        accion_cargar.triggered.connect(self.cargar_escena_archivo)

        menu_archivo.addSeparator()
        accion_importar=menu_archivo.addAction("Importar")
        accion_importar.triggered.connect(self.panel_derecho.panel_outline.abrir_explorador)

        menu_archivo.addSeparator()
        accion_salir = menu_archivo.addAction("Salir")
        accion_salir.triggered.connect(self.close)