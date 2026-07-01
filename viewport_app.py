import moderngl
import sys
import pyrr
import math
import trimesh
import os
import cv2

import numpy as np
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
from PIL import Image
from trimesh.curvature import vertex_defects

from geometria import *
from trimesh.ray.ray_pyembree import RayMeshIntersector
from PySide6.QtCore import Signal,Slot
from entidad import Entidad
from Material import Material
from Luz import *
from Sky import Sky

try:
    with open("shaders/shader.vert", "r", encoding="utf-8") as f:
        VERTEX_SHADER = f.read()

    with open("shaders/shader.frag", "r", encoding="utf-8") as f:
        FRAGMENT_SHADER = f.read()
    with open("shaders/shadow.vert","r",encoding="utf-8") as f:
        SOMBRA_VERTEX_SHADER = f.read()
    with open("shaders/shadow.frag", "r", encoding="utf-8") as f:
        SOMBRA_FRAGMENT_SHADER = f.read()



except FileNotFoundError as e:
    print(f"Error: No se encontró el archivo del shader -> {e}")
    sys.exit(1)

class Viewport(QWindow):
    objeto_seleccionado_signal = Signal(str)
    def __init__(self):
        super().__init__()
        self.ctx = None
        self.inicializado = False
        self.click_izquierdo = False
        self.click_central = False
        self.ultima_pos_raton = None
        self.material_activo = None
        self.objeto_activo = None
        self.entorno_activo = None

        self.escena = []
        self.modelos = {}
        self.materiales = {}
        self.luces_escena = []
        self.entornos = {}



        self.radio = 10.0  # Distancia fija de separación entre el ojo y el centro del mundo
        self.azimut = 0.5  # Ángulo de rotación horizontal sobre el plano XZ
        self.elevacion = 0.5  # Ángulo de elevación vertical respecto al plano horizontal

        self.camara_target = np.array([0.0, 0.0, 0.0],dtype='f4')

        formato = QSurfaceFormat()
        formato.setVersion(3,3)
        formato.setProfile(QSurfaceFormat.CoreProfile)
        formato.setDepthBufferSize(24)

        self.setSurfaceType(QWindow.OpenGLSurface)
        self.setFormat(formato)

        self.contexto_gl = QOpenGLContext(self)
        self.contexto_gl.setFormat(formato)
        self.contexto_gl.create()

    def exposeEvent(self, event):
        if self.isExposed() and not self.inicializado:
            self.init_graphics()

    def init_graphics(self):

        self.contexto_gl.makeCurrent(self)
        self.ctx = moderngl.create_context()

        self.ctx.enable(moderngl.DEPTH_TEST)

        self.shadow_size = 4096




        #Inicializar archivos de Shaders
        self.programa = self.ctx.program(vertex_shader=VERTEX_SHADER,fragment_shader=FRAGMENT_SHADER)
        self.programa_sombras = self.ctx.program(vertex_shader=SOMBRA_VERTEX_SHADER,fragment_shader=SOMBRA_FRAGMENT_SHADER)
        self.inicializado = True

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.render_frame)
        self.timer.start(16)
        '''
        if os.path.exists("church_stairway_2k.hdr"):
            self.cargar_entorno_hdr("church_stairway_2k.hdr")
        else:
            print("Aviso: Pon un archivo 'prueba.hdr' en la carpeta para activar el entorno.")
        '''
    def render_frame(self):
        if not self.inicializado or not self.isExposed():return
        self.contexto_gl.makeCurrent(self)

        ancho = int(self.width() * self.devicePixelRatio())
        alto = int(self.height() * self.devicePixelRatio())

        #matriz de proyeccion
        self.m_projection = pyrr.matrix44.create_perspective_projection(45,ancho/alto,1.0,100.0).astype('f4')
        # COORDENADAS ESFÉRICAS A CARTESIANAS: Posicionamiento trigonométrico de la cámara orbital
        cam_x = self.radio * math.cos(self.elevacion) * math.sin(self.azimut)
        cam_y = self.radio * math.sin(self.elevacion)
        cam_z = self.radio * math.cos(self.elevacion) * math.cos(self.azimut)

        #matriz vista
        self.posicion_camara = np.array([cam_x, cam_y, cam_z],dtype='f4')+self.camara_target

        vector_up = np.array([0.0, 1.0, 0.0], dtype='f4')

        self.m_view = pyrr.matrix44.create_look_at(self.posicion_camara,self.camara_target,vector_up).astype('f4')

        self.programa['u_view'].write(self.m_view)
        self.programa['u_projection'].write(self.m_projection)
        self.programa['u_pos_camara'].value = self.posicion_camara




        for l in self.luces_escena:


            if l.tipo_luz == 3 or l.tipo_luz==2:
                if l.textura_sombra is None:
                    l.textura_sombra =  self.ctx.depth_texture((self.shadow_size, self.shadow_size))
                    l.textura_sombra.filter = (moderngl.LINEAR, moderngl.LINEAR)
                    l.textura_sombra.repeat_x = False
                    l.textura_sombra.repeat_y = False
                    l.shadow_fbo = self.ctx.framebuffer(depth_attachment=l.textura_sombra)

                l.crear_mat_luz()
                l.shadow_fbo.use()
                l.shadow_fbo.clear()
                self.ctx.enable(moderngl.DEPTH_TEST)
                if 'u_light_space_matrix' in self.programa_sombras:
                    self.programa_sombras['u_light_space_matrix'].write(l.mat_espacio_luz.tobytes())
                self.dibujar_escena(self.programa_sombras, es_pase_sombras=True)


        self.ctx.screen.use()
        self.ctx.viewport = (0, 0, ancho, alto)
        self.ctx.clear(0.1, 0.1, 0.1)

        if self.escena:

            num_luces_activas = len(self.luces_escena)
            if 'u_num_luces' in self.programa:
                self.programa['u_num_luces'].value = num_luces_activas

            for i, luz in enumerate(self.luces_escena):
                nombre_pos = f"u_luces[{i}].posicion"
                nombre_col = f"u_luces[{i}].color"
                nombre_int = f"u_luces[{i}].intensidad"

                if nombre_pos in self.programa:
                    self.programa[nombre_pos].value = luz.posicion
                if nombre_col in self.programa:
                    self.programa[nombre_col].value = luz.color
                if nombre_int in self.programa:
                    self.programa[nombre_int].value = luz.intensidad

                if getattr(luz,'tipo_luz')== 1:

                    if f"u_luces[{i}].tipo" in self.programa:
                        self.programa[f"u_luces[{i}].tipo"].value = luz.tipo_luz


                elif getattr(luz, 'tipo_luz') == 2:

                    if f"u_luces[{i}].tipo" in self.programa:
                        self.programa[f"u_luces[{i}].tipo"].value = luz.tipo_luz
                    if f"u_luces[{i}].direccion" in self.programa:
                        # Si tu clase Luz no tiene dirección, apuntamos hacia abajo por defecto

                        self.programa[f"u_luces[{i}].direccion"].value = luz.direccion

                    if f"u_luces[{i}].corte_interno" in self.programa:
                        cos_externo = math.cos(math.radians(luz.corte_externo))
                        ang_int = getattr(luz, 'corte_interno')
                        cos_interno = 1.0 - (luz.corte_interno* (1.0-cos_externo))
                        self.programa[f"u_luces[{i}].corte_interno"].value = cos_interno

                    if f"u_luces[{i}].corte_externo" in self.programa:
                        ang_ext = getattr(luz, 'corte_externo')
                        self.programa[f"u_luces[{i}].corte_externo"].value = math.cos(math.radians(ang_ext))
                    slot = 8 + i
                    luz.textura_sombra.use(slot)
                    self.programa[f'u_luces[{i}].light_space_matrix'].write(luz.mat_espacio_luz.tobytes())
                    self.programa[f'u_luces[{i}].shadow_map'].value = slot
                elif getattr(luz,"tipo_luz")==3:

                    if f"u_luces[{i}].tipo" in self.programa:
                        self.programa[f"u_luces[{i}].tipo"].value = luz.tipo_luz
                    if f"u_luces[{i}].direccion" in self.programa:
                        self.programa[f"u_luces[{i}].direccion"].value = luz.direccion
                    slot = 8 + i
                    luz.textura_sombra.use(slot)
                    self.programa[f'u_luces[{i}].light_space_matrix'].write(luz.mat_espacio_luz.tobytes())
                    self.programa[f'u_luces[{i}].shadow_map'].value = slot




            self.programa['u_textura'] = 0
            self.programa["u_normal_map"] = 1
            self.programa["u_metallic_map"] = 2
            self.programa["u_roughness_map"] = 3

            if 'u_cubemap_especular' in self.programa:
                self.programa['u_cubemap_especular'] = 4
            if 'u_brdf_lut' in self.programa:
                self.programa['u_brdf_lut'] = 5

            if self.entorno_activo and self.entorno_activo.inicializado:
                self.entorno_activo.vincular(self.programa)
                max_lod = float(math.log2(self.entorno_activo.tam_cara))
                rad = self.entorno_activo.rotacion
                mat_rot_hdr = pyrr.Matrix33.from_y_rotation(rad, dtype='f4')
                if 'u_rot_hdr' in self.programa:
                    self.programa['u_rot_hdr'].write(mat_rot_hdr.tobytes())
                if 'u_max_lod' in self.programa:
                    self.programa['u_max_lod'].value = max_lod
                if 'u_brillo_hdr' in self.programa:
                    self.programa['u_brillo_hdr'].value = self.entorno_activo.brillo
            else:
                if 'u_usar_ibl' in self.programa:
                    self.programa['u_usar_ibl'] = 0


        self.dibujar_escena(self.programa,es_pase_sombras=False)
        self.contexto_gl.swapBuffers(self)

    def mousePressEvent(self, event:QMouseEvent):
        # MODO 1: Shift + Clic Izquierdo Sostenido -> Activamos rotación orbital de la escena
        if event.button() == Qt.LeftButton and (event.modifiers() & Qt.ShiftModifier):
            self.click_izquierdo = True
            self.ultima_pos_raton = event.position()
        elif event.button() == Qt.MiddleButton:
            self.click_central = True
            self.ultima_pos_raton = event.position()

        elif event.button() == Qt.LeftButton:

            origen, direccion = self.obtener_rayo_desde_click(event.position().x(),event.position().y())

            mejor_distancia =float('inf')
            objeto_seleccionado = None

            for entidad in self.escena:
                m_inv_model = pyrr.matrix44.inverse(entidad.ultima_m_model)
                origen_local = pyrr.matrix44.apply_to_vector(m_inv_model, np.append(origen, 1.0))[:3]
                direccion_local = pyrr.matrix44.apply_to_vector(m_inv_model, np.append(direccion, 0.0))[:3]

                intersector = self.modelos[entidad.nombre_geo]["intersector"]

                interscciones, indices_index, indices_trianfugulos = intersector.intersects_location(
                [origen_local],
                [direccion_local]
                )

                if len(interscciones) > 0:

                    distancia =np.linalg.norm(interscciones[0]-origen)
                    if distancia < mejor_distancia:
                        mejor_distancia = distancia
                        objeto_seleccionado = entidad

            if objeto_seleccionado:
                print(f"Has seleccionado: {objeto_seleccionado.nombre}")
                nombre = objeto_seleccionado.nombre
                self.objeto_seleccionado_signal.emit(nombre)




    def mouseMoveEvent(self, event:QMouseEvent):


            if self.ultima_pos_raton is None:
                return

            pos_actual = event.position()
            dx = pos_actual.x() - self.ultima_pos_raton.x()
            dy = pos_actual.y() - self.ultima_pos_raton.y()
            dz = pos_actual.x() - self.ultima_pos_raton.x()
            self.ultima_pos_raton = pos_actual

            # INTERSECCIÓN 1: Rotación (Clic izquierdo)
            if self.click_izquierdo and (event.modifiers() & Qt.ShiftModifier) and self.inicializado:
                self.azimut -= dx * 0.005
                self.elevacion += dy * 0.005
                self.elevacion = max(-89.0, min(self.elevacion, 89.0))
                self.requestUpdate()

            # INTERSECCIÓN 2: Paneo / Moverse en X, Y, Z (Clic central)
            elif self.click_central and self.inicializado:
                right = np.array([self.m_view[0][0], self.m_view[1][0], self.m_view[2][0]], dtype='f4')
                up = np.array([self.m_view[0][1], self.m_view[1][1], self.m_view[2][1]], dtype='f4')

                # 2. Normalizamos los vectores por seguridad
                right /= np.linalg.norm(right)
                up /= np.linalg.norm(up)

                # 3. Sensibilidad ajustada a la distancia (radio)
                # A mayor radio (cámara lejos), el desplazamiento debe ser mayor para mantener la proporción
                sensibilidad = 0.01 * (self.radio * 0.1)

                # 4. Cálculo del movimiento:
                # Aquí está el truco: NO calculamos ángulos, solo proyectamos el movimiento
                # del ratón sobre los ejes de la cámara en el mundo.
                desplazamiento = (right * (-dx * sensibilidad)) + (up * (dy * sensibilidad))

                # 5. Aplicar
                self.camara_target += desplazamiento

                # IMPORTANTE: Al cambiar el target, la cámara NO necesita moverse,
                # ella sola se reorientará en el siguiente render_frame porque
                # self.m_view usará el nuevo self.camara_target.
                self.requestUpdate()
    def mouseReleaseEvent(self, event:QMouseEvent):

        if event.button() == Qt.LeftButton and (event.modifiers() & Qt.ShiftModifier):
            self.click_izquierdo = False
        elif event.button() == Qt.MiddleButton:
            self.click_central = False

    def wheelEvent(self, event:QWheelEvent):
        grados_scroll = event.angleDelta().y()

        paso_zoom = 0.5

        if grados_scroll > 0:
            self.radio -= paso_zoom
        else:
            self.radio += paso_zoom

        self.radio = max(1.0, min(self.radio, 50))

        self.requestUpdate()


    def crear_objeto_3d(self, fig):
        vbo = self.ctx.buffer(fig.tobytes())
        vao = self.ctx.vertex_array(
            self.programa,
            [(vbo,'3f 3f','in_position','in_normal')]
        )
        return vao

    def cargar_modelo_obj(self,ruta_archivo,nombre_objeto,nombre_unico):

            """
            Carga cualquier OBJ de forma limpia usando trimesh sin fallos de contenedor.
            """
            try:
                if nombre_objeto not in self.modelos:
                    malla = trimesh.load(ruta_archivo, force='mesh')

                    intersector = RayMeshIntersector(malla)

                    # 1. Juntamos las posiciones y las normales de los vértices únicos
                    es_tipo_textura = hasattr(malla.visual, 'kind') and malla.visual.kind == 'texture'

                    tiene_uv = False
                    if es_tipo_textura and hasattr(malla.visual, 'uv') and malla.visual.uv is not None:
                        if len(malla.visual.uv) > 0:
                            tiene_uv = True

                    # 2. Empaquetamos los datos según el resultado
                    if tiene_uv:
                        tangentes = self.calcular_tangentes(malla)

                        # Formato completo: Posición (3f), Normal (3f), UVs (2f)
                        datos_vram = np.hstack((malla.vertices, malla.vertex_normals, malla.visual.uv,tangentes)).astype('f4')
                        formato_layout = '3f 3f 2f 3f'
                        atributos = ('in_position', 'in_normal', 'in_uv','in_tangent')
                    else:
                        # Formato seguro sin texturas: Posición (3f), Normal (3f)
                        datos_vram = np.hstack((malla.vertices, malla.vertex_normals)).astype('f4')
                        formato_layout = '3f 3f'
                        atributos = ('in_position', 'in_normal')
                    vbo = self.ctx.buffer(datos_vram.tobytes())

                    # 2. CRÍTICO: Extraemos los índices de las caras (los triángulos)
                    # ModernGL necesita que los índices sean enteros de 32 bits sin signo ('i4')
                    indices_caras = malla.faces.astype('i4')
                    ibo = self.ctx.buffer(indices_caras.tobytes())

                    #Vao para sombras
                    datos_vetices = malla.vertices
                    datos_vram = np.hstack(datos_vetices, dtype='f4')
                    vbo_sombras = self.ctx.buffer(datos_vram.tobytes())

                    vao_sombra = self.ctx.vertex_array(
                        self.programa_sombras,
                        [(vbo_sombras, '3f', 'in_position')],
                        ibo
                    )


                    # 3. Creamos el VAO pasándole el 'index_buffer' al final
                    vao = self.ctx.vertex_array(
                        self.programa,
                        [(vbo, formato_layout, *atributos)],
                        index_buffer=ibo  # <-- Esto le dice a la GPU cómo unir los puntos
                    )

                    self.modelos[nombre_objeto] = {"vao": vao,
                                                   "intersector": intersector,
                                                   "malla": malla,
                                                   "vao_sombras":vao_sombra}
                    nueva_entidad = Entidad(nombre_objeto,nombre_unico)

                    print(f"Modelo '{ruta_archivo}' cargado e indexado con éxito.")
                    return nueva_entidad
                else:
                    nueva_entidad = Entidad(nombre_objeto,nombre_unico)
                    return nueva_entidad
            except Exception as e:
                print(f"Error al cargar con trimesh: {e}")
                sys.exit(1)

    def obtener_rayo_desde_click(self,x,y):

        ancho = self.width()
        alto = self.height()

        x_ndc = (2.0*x)/ancho -1.0
        y_ndc = 1.0 - (2.0*y)/alto

        punto_ndc = np.array([x_ndc, y_ndc,-1.0,1.0],dtype='f4')

        m_inversa_proy = pyrr.matrix44.inverse(self.m_projection)
        m_inversa_vista = pyrr.matrix44.inverse(self.m_view)

        punto_ojo = pyrr.matrix44.apply_to_vector(m_inversa_proy, punto_ndc)
        punto_ojo[2] = -1.0
        punto_ojo[3] = 0.0

        direccion_mundo= pyrr.matrix44.apply_to_vector(m_inversa_vista, punto_ojo)

        return self.posicion_camara, direccion_mundo[:3]

    def cargar_texturas (self,ruta_archivo,es_normal=False):
        imagen = Image.open(ruta_archivo).transpose(Image.FLIP_TOP_BOTTOM)
        imagen = imagen.convert('RGBA')

        textura = self.ctx.texture(
            size = imagen.size,
            components = 4,
            data = imagen.tobytes()
        )
        if not es_normal:
            textura.build_mipmaps()
            textura.filter = (moderngl.LINEAR_MIPMAP_LINEAR,moderngl.LINEAR)
        return textura

    def carga_material (self,nombre_material):

        nuevo_material = Material(nombre_material)
        return nuevo_material

    def carga_luz (self,nombre_luz):
        nuevo_luz = LuzPuntual(nombre_luz)
        return nuevo_luz

    def asignar_material_a_objeto_activo(self,nombre):

        self.objeto_activo.material = nombre
        self.objeto_activo.tiene_material = True
        print(f"Material {nombre} asignado a {self.objeto_activo.nombre}")
        print(f"{self.objeto_activo.nombre} tiene asignado {self.objeto_activo.material}")

    def obtener_datos_materiales(self):
        datos = {}
        for nombre, mat in self.materiales.items():
            datos[nombre]={
                "albedo_path":mat.ruta_albedo,
                "normal_path":mat.ruta_normal,
                "metallic_path":mat.ruta_mapa_metallic,
                "roughness_path":mat.ruta_mapa_roughness,
                "color":mat.color.tolist(),
                "roughness":mat.roughness,
                "metallic":mat.metallic
            }
        return datos

    def obtener_datos_entorno(self):
        datos = {}
        for nombre, ent in self.entornos.items():
            datos[nombre]={
                "nombre":ent.nombre,
                "ruta_hdr":ent.ruta_hdr,
                "brillo":ent.brillo,
                "rotacion":ent.rotacion,
                "activo":ent.activo
            }
        return datos

    def obtener_datos_escena(self):

        return [{
            "nombre":e.nombre,
            "nombre_geo": e.nombre_geo,
            "posicion": e.posicion.tolist(),
            "rotacion": e.rotacion.tolist(),
            "escala": e.escala.tolist(),
            "material":e.material,
            "ruta":e.ruta
        }for e in self.escena]

    def obtener_luces_escena(self):
        for l in self.luces_escena:
            if l.tipo_luz == 1:
                return [{
                    "nombre":l.nombre,
                    "posicion":l.posicion,
                    "color":l.color,
                    "tipo":l.tipo,
                    "intensidad":l.intensidad,
                    "tipo_luz":l.tipo_luz
                }]
            elif l.tipo_luz == 2:
                return [{
                    "nombre": l.nombre,
                    "posicion": l.posicion,
                    "color": l.color,
                    "tipo": l.tipo,
                    "intensidad": l.intensidad,
                    "tipo_luz": l.tipo_luz,
                    "rotacion":l.rotacion.tolist(),
                    "corte_interno":l.corte_interno,
                    "corte_externo":l.corte_externo,
                    "direccion":l.direccion.tolist()

                }]
            elif l.tipo_luz == 3:
                return [{
                    "nombre": l.nombre,
                    "posicion": l.posicion,
                    "color": l.color,
                    "tipo": l.tipo,
                    "intensidad": l.intensidad,
                    "tipo_luz": l.tipo_luz,
                    "rotacion":l.rotacion.tolist(),
                    "direccion":l.direccion.tolist()
                }]



    def cargar_escena_desde_datos (self,data):

        self.limpiar_escena()
        if 'materiales' in data.keys():
            for nombre, info in data["materiales"].items():
                nuevo_mat = Material(nombre)
                nuevo_mat.color = np.array(info["color"],dtype='f4')
                nuevo_mat.roughness = info.get("roughness")
                nuevo_mat.metallic = info.get("metallic")
                ruta = info.get("albedo_path")
                print(ruta)
                if ruta and os.path.exists(ruta):
                    print("Ejecutando ruta")
                    nuevo_mat.albedo = self.cargar_texturas(ruta)
                    nuevo_mat.ruta_albedo = ruta
                    nuevo_mat.tiene_albedo = True

                ruta_normal = info.get("normal_path")
                if ruta_normal and os.path.exists(ruta_normal):
                    nuevo_mat.normal = self.cargar_texturas(ruta_normal)
                    nuevo_mat.ruta_normal = ruta_normal
                    nuevo_mat.tiene_normal = True
                ruta_metallic = info.get("metallic_path")
                if ruta_metallic and os.path.exists(ruta_metallic):
                    nuevo_mat.mapa_metallic = self.cargar_texturas(ruta_metallic)
                    nuevo_mat.ruta_mapa_metallic = ruta_metallic
                    nuevo_mat.tiene_mapa_metallic = True

                ruta_roughness = info.get("roughness_path")
                if ruta_roughness and os.path.exists(ruta_roughness):
                    nuevo_mat.mapa_roughness = self.cargar_texturas(ruta_roughness)
                    nuevo_mat.ruta_mapa_roughness = ruta_roughness
                    nuevo_mat.tiene_mapa_roughness = True

                self.materiales[nombre] = nuevo_mat
        if "escena" in data.keys():
            for e_data in data["escena"]:

                ruta_geo = e_data.get("ruta")

                entidad_temp = self.cargar_modelo_obj(ruta_geo,e_data["nombre_geo"],e_data["nombre"])
                entidad_temp.posicion = np.array(e_data["posicion"], dtype="f4")
                if e_data["material"] is None :
                    print("no hay material")
                    entidad_temp.tiene_material = False
                else:
                    entidad_temp.material = e_data["material"]
                    entidad_temp.tiene_material = True
                entidad_temp.escala =np.array(e_data["escala"],dtype='f4')

                entidad_temp.rotacion = np.array(e_data["rotacion"],dtype='f4')
                entidad_temp.ruta = ruta_geo
                self.escena.append(entidad_temp)
        if "luces" in data.keys():
            for l_data in data["luces"]:
                if l_data["tipo_luz"] == 1:
                    nueva_luz = LuzPuntual(l_data["nombre"])
                    nueva_luz.posicion = l_data["posicion"]
                    nueva_luz.tipo = l_data["tipo"]
                    nueva_luz.intensidad = l_data["intensidad"]
                    nueva_luz.color = l_data["color"]
                    nueva_luz.tipo_luz = l_data["tipo_luz"]
                elif l_data["tipo_luz"] == 2:
                    nueva_luz = LuzFoco(l_data["nombre"])
                    nueva_luz.posicion = l_data["posicion"]
                    nueva_luz.tipo = l_data["tipo"]
                    nueva_luz.intensidad = l_data["intensidad"]
                    nueva_luz.color = l_data["color"]
                    nueva_luz.tipo_luz = l_data["tipo_luz"]
                    nueva_luz.rotacion =np.array(l_data["rotacion"],dtype='f4')
                    nueva_luz.direccion = np.array(l_data["direccion"],dtype='f4')
                    nueva_luz.corte_interno = l_data["corte_interno"]
                    nueva_luz.corte_externo = l_data["corte_externo"]
                    nueva_luz.crear_mat_luz()
                elif l_data["tipo_luz"] == 3:
                    nueva_luz = LuzDireccional(l_data["nombre"])
                    nueva_luz.posicion = l_data["posicion"]
                    nueva_luz.tipo = l_data["tipo"]
                    nueva_luz.intensidad = l_data["intensidad"]
                    nueva_luz.color = l_data["color"]
                    nueva_luz.tipo_luz = l_data["tipo_luz"]
                    nueva_luz.rotacion = np.array(l_data["rotacion"],dtype='f4')
                    nueva_luz.direccion = np.array(l_data["direccion"],dtype='f4')
                    nueva_luz.crear_mat_luz()

            self.luces_escena.append(nueva_luz)
        if "entornos" in data.keys():
            for nombre, info in data["entornos"].items():
                textura = None
                ruta = info.get("ruta_hdr")
                nuevo_entorno = Sky(nombre,textura,ruta)
                nuevo_entorno.rotacion = info.get("rotacion")
                nuevo_entorno.brillo = info.get("brillo")
                nuevo_entorno.activo = info.get("activo")
                if nuevo_entorno.activo:
                    self.entorno_activo = nuevo_entorno
                self.entornos[nombre] = nuevo_entorno
                self.cargar_nuevo_entorno(ruta,nuevo_entorno)

    def limpiar_escena (self):
        self.escena = []
        self.luces_escena = []
        self.entorno_activo = None
        self.objeto_activo = None
        self.entorno_activo = None
        while self.materiales:
            nombre_material, material = self.materiales.popitem()
            if material is not None:
                if hasattr(material, "albedo") and material.albedo:
                    material.albedo.release()
                if hasattr(material, "normal") and material.normal:
                    material.normal.release()
                if hasattr(material, "mapa_roughness") and material.mapa_roughness:
                    material.mapa_roughness.release()
                if hasattr(material, "mapa_metallic") and material.mapa_metallic:
                    material.mapa_metallic.release()
        while self.modelos:
            nombre_objeto, objeto = self.modelos.popitem()
            if objeto is not None:
                objeto["vao"].release()
        while self.entornos:
            nombre_entorno, entorno = self.entornos.popitem()
            if entorno is not None:
                if hasattr(entorno, "textura_hdr_2d") and entorno.textura_hdr_2d:

                    entorno.textura_hdr_2d.release()

                if hasattr(entorno, "textura_hdri_cubo") and entorno.textura_hdri_cubo:

                    entorno.textura_hdri_cubo.release()

    def cargar_nuevo_entorno (self,ruta_hdr,entorno):
        try:


            img_data = cv2.imread(ruta_hdr,cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR)
            if img_data is None:
                print(f"Error: Nose pudo leer el archivo {ruta_hdr}")
                return

            img_data = cv2.cvtColor(img_data, cv2.COLOR_BGR2RGB)
            img_data = cv2.flip(img_data,0)

            img_data = np.ascontiguousarray(img_data, dtype=np.float32)

            ancho, alto, _ = img_data.shape
            textura_temp = self.ctx.texture(
                size=(ancho,alto),
                components=3,
                data=img_data.tobytes(),
                dtype="f4"
            )

            entorno.textura_hdr_2d = textura_temp
            entorno.ruta_hdr=ruta_hdr
            entorno.cargar(self.ctx)


            #self.proyectar_hdri_a_cubemap(textura_temp)
            textura_temp.release()



            #self.prefiltrar_cubemap_especular()
            print("Exito. Cubemap listo en memoria")
        except Exception as e:
            print(f"Error al cargar HDR: {e}")

    def calcular_tangentes(self,malla):
        # 1. Obtener posiciones y UVs de cada triángulo
        f = malla.faces
        v0, v1, v2 = malla.vertices[f[:, 0]], malla.vertices[f[:, 1]], malla.vertices[f[:, 2]]
        uv0, uv1, uv2 = malla.visual.uv[f[:, 0]], malla.visual.uv[f[:, 1]], malla.visual.uv[f[:, 2]]

        # 2. Calcular vectores de borde en el espacio 3D y espacio UV
        edge1, edge2 = v1 - v0, v2 - v0
        duv1, duv2 = uv1 - uv0, uv2 - uv0

        # 3. Resolver la ecuación de la tangente para cada cara de golpe
        r = 1.0 / (duv1[:, 0] * duv2[:, 1] - duv1[:, 1] * duv2[:, 0] + 1e-10)
        tangentes_caras = ((edge1 * duv2[:, 1, None] - edge2 * duv1[:, 1, None]) * r[:, None]).astype('f4')

        # 4. Acumular las tangentes en los vértices correspondientes
        tangentes_vertices = np.zeros_like(malla.vertices, dtype='f4')
        np.add.at(tangentes_vertices, f[:, 0], tangentes_caras)
        np.add.at(tangentes_vertices, f[:, 1], tangentes_caras)
        np.add.at(tangentes_vertices, f[:, 2], tangentes_caras)

        # 5. Ortogonalizar con respecto a la normal (Gram-Schmidt vectorizado)
        n = malla.vertex_normals
        t = tangentes_vertices
        t_proyectada = t - np.sum(t * n, axis=1, keepdims=True) * n

        # Normalizar de forma segura para evitar divisiones por cero
        normas = np.linalg.norm(t_proyectada, axis=1, keepdims=True)
        return np.where(normas > 0, t_proyectada / normas, np.array([1.0, 0.0, 0.0], dtype='f4'))

    def dibujar_escena (self, programa,es_pase_sombras = False):
        for entidad in self.escena:
            nombre_geo = entidad.nombre_geo
            if nombre_geo not in self.modelos or self.modelos[nombre_geo] is None:
                continue
            m_model = entidad.actualizar_matriz()

            if 'u_model' in programa:
                programa['u_model'].write(m_model)

            if es_pase_sombras:
                vao_sombra = self.modelos[nombre_geo]['vao_sombras']
                vao_sombra.render(moderngl.TRIANGLES)
            else:
                if entidad.tiene_material:
                    material = self.materiales[entidad.material]
                    programa['u_tiene_material'] = 1
                    if material.tiene_albedo:
                        textura = material.albedo
                        textura.use(location=0)
                        programa["u_tiene_albedo"] = 1

                    elif not material.tiene_albedo:
                        programa["u_color_material"].write(material.color)
                        programa["u_tiene_albedo"] = 0
                    if material.tiene_normal:
                        normal = material.normal
                        normal.use(location=1)
                        programa["u_tiene_normal"] = 1

                    elif not material.tiene_normal:
                        programa["u_tiene_normal"] = 0

                    if material.tiene_mapa_metallic:
                        mapa_metallic = material.mapa_metallic
                        mapa_metallic.use(location=2)
                        programa["u_tiene_metallic_map"] = 1

                    else:
                        programa["u_tiene_metallic_map"] = 0

                    programa["u_metallic"].value = material.metallic

                    if material.tiene_mapa_roughness:
                        mapa_roughness = material.mapa_roughness
                        mapa_roughness.use(location=3)
                        programa["u_tiene_roughness_map"] = 1
                    else:
                        programa["u_tiene_roughness_map"] = 0
                    programa["u_roughness"].value = material.roughness
                else:
                    programa['u_tiene_material'] = 0
                    programa['u_tiene_albedo'] = 0
                    programa['u_tiene_normal'] = 0
                    programa['u_tiene_metallic_map'] = 0
                    programa["u_tiene_roughness_map"] = 0
                    programa["u_metallic"].value = 0.5
                    programa["u_roughness"].value = 0.5

                vao_a_dibujar = self.modelos.get(nombre_geo)['vao']
                vao_a_dibujar.render(mode=moderngl.TRIANGLES)

