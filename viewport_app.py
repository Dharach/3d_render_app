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
from Luz import Luz

try:
    with open("shaders/shader.vert", "r", encoding="utf-8") as f:
        VERTEX_SHADER = f.read()

    with open("shaders/shader.frag", "r", encoding="utf-8") as f:
        FRAGMENT_SHADER = f.read()
    with open("shaders/cubemap.vert","r", encoding="utf-8") as f:
        CUBEMAP_VERTEX_SHADER = f.read()
    with open("shaders/cubemap.frag","r", encoding="utf-8") as f:
        CUBEMAP_FRAGMENT_SHADER = f.read()
    with open("shaders/lut.vert","r",encoding="utf-8") as f:
        LUT_VERTEX_SHADER = f.read()
    with open("shaders/lut.frag","r",encoding="utf-8") as f:
        LUT_FRAGMENT_SHADER = f.read()
    with open("shaders/filtro_cubemap.vert","r",encoding="utf-8") as f:
        FILTRO_VERTEX_SHADER = f.read()
    with open("shaders/filtro_cubemap.frag","r",encoding="utf-8") as f:
        FILTRO_FRAGMENT_SHADER = f.read()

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



        self.radio = 10.0  # Distancia fija de separación entre el ojo y el centro del mundo
        self.azimut = 0.5  # Ángulo de rotación horizontal sobre el plano XZ
        self.elevacion = 0.5  # Ángulo de elevación vertical respecto al plano horizontal

        self.escena = [ ]
        self.modelos = {}
        self.materiales = {}
        self.luces_escena = []

        self.textura_hdri_cubo = None
        self.textura_lut = None
        self.max_lod_hdri = 0.0
        self.tam_cara_cubemap = 2048

        self.camara_target = np.array([0.0, 0.0, 0.0],dtype='f4')


        formato = QSurfaceFormat()
        formato.setVersion(3,3)
        formato.setProfile(QSurfaceFormat.CoreProfile)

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

        #Inicializar archivos de Shaders
        self.programa = self.ctx.program(vertex_shader=VERTEX_SHADER,fragment_shader=FRAGMENT_SHADER)

        self.inicializado = True

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.render_frame)
        self.timer.start(16)

        if os.path.exists("church_stairway_2k.hdr"):
            self.cargar_entorno_hdr("church_stairway_2k.hdr")
        else:
            print("Aviso: Pon un archivo 'prueba.hdr' en la carpeta para activar el entorno.")

    def render_frame(self):
        if not self.inicializado or not self.isExposed():return
        self.contexto_gl.makeCurrent(self)

        ancho = int(self.width() * self.devicePixelRatio())
        alto = int(self.height() * self.devicePixelRatio())
        self.ctx.screen.use()

        self.ctx.viewport = (0, 0, ancho, alto)

        self.ctx.clear(0.1,0.1,0.1)

        #matriz de proyeccion
        self.m_projection = pyrr.matrix44.create_perspective_projection(45,ancho/alto,1.0,100.0).astype('f4')
        # COORDENADAS ESFÉRICAS A CARTESIANAS: Posicionamiento trigonométrico de la cámara orbital
        cam_x = self.radio * math.cos(self.elevacion) * math.sin(self.azimut)
        cam_y = self.radio * math.sin(self.elevacion)
        cam_z = self.radio * math.cos(self.elevacion) * math.cos(self.azimut)


        #matriz vista
        self.posicion_camara = np.array([cam_x, cam_y, cam_z],dtype='f4')+self.camara_target

        vector_arriba = [0.0, 1.0, 0.0]

        vector_up = np.array([0.0, 1.0, 0.0], dtype='f4')

        self.m_view = pyrr.matrix44.create_look_at(self.posicion_camara,self.camara_target,vector_up).astype('f4')


        self.programa['u_view'].write(self.m_view)
        self.programa['u_projection'].write(self.m_projection)

        self.programa['u_pos_camara'].value = self.posicion_camara
        if not self.escena == []:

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

            self.programa['u_textura'] = 0
            self.programa["u_normal_map"] = 1
            self.programa["u_metallic_map"] = 2
            self.programa["u_roughness_map"] = 3

            if 'u_cubemap_especular' in self.programa:
                self.programa['u_cubemap_especular'] = 4
            if 'u_brdf_lut' in self.programa:
                self.programa['u_brdf_lut'] = 5


            for entidad in self.escena:
            # 1. Recuperamos el nombre del modelo y su posición de la entidad actual
                nombre_geo = entidad.nombre_geo

                try:
                    if entidad.tiene_material:
                        material = self.materiales[entidad.material]
                        self.programa['u_tiene_material'] = 1
                        if material.tiene_albedo:
                            textura = material.albedo
                            textura.use(location = 0)
                            self.programa["u_tiene_albedo"] = 1

                        elif not material.tiene_albedo:
                            self.programa["u_color_material"].write(material.color)
                            self.programa["u_tiene_albedo"]= 0
                        if material.tiene_normal:
                            normal = material.normal
                            normal.use(location = 1)
                            self.programa["u_tiene_normal"] = 1

                        elif not material.tiene_normal:
                            self.programa["u_tiene_normal"] = 0

                        if material.tiene_mapa_metallic:
                            mapa_metallic = material.mapa_metallic
                            mapa_metallic.use(location = 2)
                            self.programa["u_tiene_metallic_map"] = 1

                        else:
                            self.programa["u_tiene_metallic_map"] = 0

                        self.programa["u_metallic"].value = material.metallic

                        if material.tiene_mapa_roughness:
                            mapa_roughness = material.mapa_roughness
                            mapa_roughness.use(location = 3)
                            self.programa["u_tiene_roughness_map"] = 1
                        else:
                            self.programa["u_tiene_roughness_map"] = 0
                        self.programa["u_roughness"].value = material.roughness
                    else:
                        self.programa['u_tiene_material'] = 0
                        self.programa['u_tiene_albedo'] = 0
                        self.programa['u_tiene_normal'] = 0
                        self.programa['u_tiene_metallic_map'] = 0
                        self.programa["u_tiene_roughness_map"] = 0
                        self.programa["u_metallic"].value = 0.5
                        self.programa["u_roughness"].value = 0.5


                except Exception as e:
                    print(f"Error: {e}")

                if nombre_geo not in self.modelos or self.modelos[nombre_geo] is None:
                    continue

                if getattr(self, 'textura_hdri_cubo', None) is not None and getattr(self, 'textura_lut', None) is not None:

                    self.textura_hdri_cubo.use(location=4)
                    self.textura_lut.use(location=5)
                    max_lod = float(math.log2(self.tam_cara_cubemap))

                    if 'u_usar_ibl' in self.programa:
                        self.programa['u_usar_ibl'] = 1
                    if 'u_max_lod' in self.programa:
                        self.programa['u_max_lod'].value = max_lod
                else:
                    if 'u_usar_ibl' in self.programa:
                        self.programa['u_usar_ibl'] = 0
                # 2. Calculamos su matriz de transformación
                m_model = entidad.actualizar_matriz()

                self.programa['u_model'].write(m_model)
                self.programa["u_color"].write(np.array([1.0,0.4,0.2],dtype='f4'))


                #informacion de las luces para el shader de fragmentos

                # 3. Buscamos el VAO correspondiente en nuestro diccionario y lo pintamos
                vao_a_dibujar = self.modelos.get(nombre_geo)['vao']
                vao_a_dibujar.render(mode=moderngl.TRIANGLES)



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
                    if malla.visual.uv is not None:
                        datos_vram = np.hstack((malla.vertices, malla.vertex_normals,malla.visual.uv)).astype('f4')
                    else:
                        datos_vram = np.hstack((malla.vertices, malla.vertex_normals)).astype('f4')
                    vbo = self.ctx.buffer(datos_vram.tobytes())

                    # 2. CRÍTICO: Extraemos los índices de las caras (los triángulos)
                    # ModernGL necesita que los índices sean enteros de 32 bits sin signo ('i4')
                    indices_caras = malla.faces.astype('i4')
                    ibo = self.ctx.buffer(indices_caras.tobytes())


                    # 3. Creamos el VAO pasándole el 'index_buffer' al final
                    vao = self.ctx.vertex_array(
                        self.programa,
                        [(vbo, '3f 3f 2f', 'in_position', 'in_normal','in_uv')],
                        index_buffer=ibo  # <-- Esto le dice a la GPU cómo unir los puntos
                    )

                    self.modelos[nombre_objeto] = {"vao": vao,
                                                   "intersector": intersector,
                                                   "malla": malla}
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
        nuevo_luz = Luz(nombre_luz)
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

        return [{
            "nombre":l.nombre,
            "posicion":l.posicion,
            "color":l.color,
            "tipo":l.tipo,
            "intensidad":l.intensidad

        }for l in self.luces_escena]

    def cargar_escena_desde_datos (self,data):
        self.escena = []
        self.materiales = {}
        self.luces_escena = []
        if 'materiales' in data.keys():
            for nombre, info in data["materiales"].items():
                nuevo_mat = Material(nombre)
                nuevo_mat.color = np.array(info["color"],dtype='f4')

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

        for l_data in data["luces"]:
            nueva_luz = Luz(l_data["nombre"])
            nueva_luz.posicion = l_data["posicion"]
            nueva_luz.tipo = l_data["tipo"]
            nueva_luz.intensidad = l_data["intensidad"]
            nueva_luz.color = l_data["color"]
            self.luces_escena.append(nueva_luz)

    def proyectar_hdri_a_cubemap(self,textura_hdr_2d):

        prog_proyeccion = self.ctx.program(
            vertex_shader=CUBEMAP_VERTEX_SHADER,
            fragment_shader=CUBEMAP_FRAGMENT_SHADER,
        )

        vertices_cubo = CUBO
        vbo = self.ctx.buffer(vertices_cubo.tobytes())
        vao = self.ctx.vertex_array(prog_proyeccion, [(vbo, '3f', 'in_position')])

        mat_proyeccion = pyrr.matrix44.create_perspective_projection_matrix(90.0, 1.0, 0.1, 10.0, dtype='f4')
        matrices_vista = [
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([1, 0, 0]), np.array([0, -1, 0]), dtype='f4'),
            # +X
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([-1, 0, 0]), np.array([0, -1, 0]), dtype='f4'),
            # -X
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([0, 1, 0]), np.array([0, 0, 1]), dtype='f4'),
            # +Y
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([0, -1, 0]), np.array([0, 0, -1]), dtype='f4'),
            # -Y
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([0, 0, 1]), np.array([0, -1, 0]), dtype='f4'),
            # +Z
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([0, 0, -1]), np.array([0, -1, 0]), dtype='f4')
            # -Z
        ]

        if "u_projection" in prog_proyeccion:
            prog_proyeccion["u_projection"].write(mat_proyeccion.tobytes())
        elif "u_proyeccion" in prog_proyeccion:
            prog_proyeccion["u_proyeccion"].write(mat_proyeccion.tobytes())

        textura_hdr_2d.use(location=0)
        if "u_mapa_equirectangular" in prog_proyeccion:
            prog_proyeccion["u_mapa_equirectangular"] = 0

        viejas_dimensiones = self.ctx.viewport
        self.ctx.viewport = (0, 0, self.tam_cara_cubemap, self.tam_cara_cubemap)

        # Creamos un FBO con una textura 2D limpia para capturar el renderizado sin errores de attachment
        textura_fbo_aux = self.ctx.texture((self.tam_cara_cubemap, self.tam_cara_cubemap), 3, dtype="f4")
        fbo_render = self.ctx.framebuffer(color_attachments=[textura_fbo_aux])

        datos_6_caras = b""

        for i in range(6):
            if "u_vista" in prog_proyeccion:
                prog_proyeccion['u_vista'].write(matrices_vista[i].tobytes())
            elif "u_view" in prog_proyeccion:
                prog_proyeccion['u_view'].write(matrices_vista[i].tobytes())

            fbo_render.use()
            fbo_render.clear()
            vao.render(mode=moderngl.TRIANGLES)

            # Extraemos los bytes de la GPU y los concatenamos en el búfer de memoria
            datos_6_caras += fbo_render.read(components=3, dtype='f4')

        # Ahora sí: inicializamos la textura de cubo pasándole todos los datos binarios juntos
        self.textura_hdri_cubo = self.ctx.texture_cube(
            size=(self.tam_cara_cubemap, self.tam_cara_cubemap),
            components=3,
            data=datos_6_caras,
            dtype="f4"
        )
        self.textura_hdri_cubo.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.textura_hdri_cubo.build_mipmaps()

        # Limpieza estricta de recursos intermedios
        self.ctx.viewport = viejas_dimensiones
        fbo_render.release()
        textura_fbo_aux.release()
        vbo.release()
        vao.release()
        prog_proyeccion.release()
        print("Paso 1 completado: Cubemap nativo generado con éxito.")

    def cargar_entorno_hdr(self,ruta_hdr):
        try:
            self.generar_brdf_lut_automatica()
            img_data = cv2.imread(ruta_hdr,cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR)
            if img_data is None:
                print(f"Error: Nose pudo leer el archivo {ruta_hdr}")
                return

            img_data = cv2.cvtColor(img_data, cv2.COLOR_BGR2RGB)
            img_data = cv2.flip(img_data,0)
            img_data = cv2.cvtColor(img_data, cv2.COLOR_BGR2RGB)
            img_data = np.ascontiguousarray(img_data, dtype=np.float32)

            ancho, alto, _ = img_data.shape
            textura_temp = self.ctx.texture(
                size=(ancho,alto),
                components=3,
                data=img_data.tobytes(),
                dtype="f4"
            )

            self.proyectar_hdri_a_cubemap(textura_temp)
            textura_temp.release()

            self.prefiltrar_cubemap_especular()
            print("Exito. Cubemap listo en memoria")
        except Exception as e:
            print(f"Error al cargar HDR: {e}")

    def generar_brdf_lut_automatica(self):
        if self.textura_lut is not None:
            return
        self.textura_lut = self.ctx.texture((512,512),2,dtype="f4")
        self.textura_lut.filter = (moderngl.LINEAR,moderngl.LINEAR)
        self.textura_lut.clamp_to_edge = True

        prog_lut = self.ctx.program(
            vertex_shader=LUT_VERTEX_SHADER,
            fragment_shader=LUT_FRAGMENT_SHADER,
        )
        vertices_quad = np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, -1.0, 1.0, 1.0, -1.0, 1.0, 1.0], dtype='f4')
        vbo = self.ctx.buffer(vertices_quad.tobytes())
        vao = self.ctx.vertex_array(prog_lut, [(vbo, '2f', 'in_position')])

        fbo_lut = self.ctx.framebuffer(color_attachments=[self.textura_lut])
        fbo_lut.use()
        vao.render(mode=moderngl.TRIANGLES)

        fbo_lut.release()
        vbo.release()
        vao.release()
        prog_lut.release()

    def prefiltrar_cubemap_especular(self):
        prog_filtro = self.ctx.program(
            vertex_shader=FILTRO_VERTEX_SHADER,
            fragment_shader=FILTRO_FRAGMENT_SHADER,
        )

        vertices_cubo = CUBO
        vbo = self.ctx.buffer(vertices_cubo.tobytes())
        vao = self.ctx.vertex_array(prog_filtro, [(vbo, '3f', 'in_position')])

        mat_proyeccion = pyrr.matrix44.create_perspective_projection_matrix(90.0, 1.0, 0.1, 10.0, dtype='f4')
        matrices_vista = [
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([1, 0, 0]), np.array([0, -1, 0]), dtype='f4'),
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([-1, 0, 0]), np.array([0, -1, 0]), dtype='f4'),
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([0, 1, 0]), np.array([0, 0, 1]), dtype='f4'),
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([0, -1, 0]), np.array([0, 0, -1]), dtype='f4'),
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([0, 0, 1]), np.array([0, -1, 0]), dtype='f4'),
            pyrr.matrix44.create_look_at(np.array([0, 0, 0]), np.array([0, 0, -1]), np.array([0, -1, 0]), dtype='f4')
        ]

        if "u_projection" in prog_filtro:
            prog_filtro["u_projection"].write(mat_proyeccion.tobytes())
        elif "u_proyeccion" in prog_filtro:
            prog_filtro["u_proyeccion"].write(mat_proyeccion.tobytes())

        # Vinculamos el cubemap base que ya calculamos en el paso 1
        self.textura_hdri_cubo.use(location=0)
        if "u_cubemap_base" in prog_filtro:
            prog_filtro["u_cubemap_base"] = 0

        viejas_dimensiones = self.ctx.viewport

        # Creamos una NUEVA textura de cubo para almacenar los niveles pre-filtrados sin romper la anterior
        self.textura_hdri_especular = self.ctx.texture_cube(
            size=(self.tam_cara_cubemap, self.tam_cara_cubemap),
            components=3,
            dtype="f4"
        )
        self.textura_hdri_especular.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.textura_hdri_especular.build_mipmaps()

        # Creamos un FBO auxiliar para realizar las pasadas de renderizado
        textura_fbo_aux = self.ctx.texture((self.tam_cara_cubemap, self.tam_cara_cubemap), 3, dtype="f4")
        fbo_filtro = self.ctx.framebuffer(color_attachments=[textura_fbo_aux])

        datos_filtrados = b""

        # Hacemos una simulación básica o cálculo directo por cara
        for i in range(6):
            if "u_vista" in prog_filtro:
                prog_filtro['u_vista'].write(matrices_vista[i].tobytes())
            elif "u_view" in prog_filtro:
                prog_filtro['u_view'].write(matrices_vista[i].tobytes())

            if "u_roughness" in prog_filtro:
                prog_filtro['u_roughness'].value = 0.2
            fbo_filtro.use()
            fbo_filtro.clear()
            vao.render(mode=moderngl.TRIANGLES)

            datos_filtrados += fbo_filtro.read(components=3, dtype='f4')

        # Asignamos los datos limpios a nuestra nueva textura especular independiente
        self.textura_hdri_especular.release()
        self.textura_hdri_especular = self.ctx.texture_cube(
            size=(self.tam_cara_cubemap, self.tam_cara_cubemap),
            components=3,
            data=datos_filtrados,
            dtype="f4"
        )
        self.textura_hdri_especular.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.textura_hdri_especular.build_mipmaps()

        # Liberación estricta y restauración del entorno de trabajo
        self.ctx.viewport = viejas_dimensiones
        fbo_filtro.release()
        textura_fbo_aux.release()
        vbo.release()
        vao.release()
        prog_filtro.release()
        print("Paso 4 completado: Mipmaps pre-filtrados generados de forma independiente.")



