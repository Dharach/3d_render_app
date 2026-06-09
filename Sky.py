import moderngl
import math
import pyrr
import cv2
import numpy as np
from PySide6.QtGui import QImage, QPixmap

from geometria import *

with open("shaders/cubemap.vert", "r", encoding="utf-8") as f:
    CUBEMAP_VERTEX_SHADER = f.read()
with open("shaders/cubemap.frag", "r", encoding="utf-8") as f:
    CUBEMAP_FRAGMENT_SHADER = f.read()
with open("shaders/lut.vert", "r", encoding="utf-8") as f:
    LUT_VERTEX_SHADER = f.read()
with open("shaders/lut.frag", "r", encoding="utf-8") as f:
    LUT_FRAGMENT_SHADER = f.read()
with open("shaders/filtro_cubemap.vert", "r", encoding="utf-8") as f:
    FILTRO_VERTEX_SHADER = f.read()
with open("shaders/filtro_cubemap.frag", "r", encoding="utf-8") as f:
    FILTRO_FRAGMENT_SHADER = f.read()

class Sky():
    _textura_lut_compartida = None

    def __init__(self, nombre, textura_hdr,ruta_hdr,tam_cara=2048):
        self.nombre = nombre
        self.tam_cara = tam_cara
        self.textura_hdr_2d = textura_hdr
        self.ruta_hdr = ruta_hdr
        self.tipo ="entorno"
        self.brillo = 1.0
        self.imagen_hdr = None
        self.rotacion = 0.0
        self.activo = False

        self.textura_hdri_cubo = None
        self.inicializado = False

    @classmethod
    def inicializar_lut_globlal(cls,ctx):

        if cls._textura_lut_compartida is not None:
            return

        cls._textura_lut_compartida = ctx.texture((512, 512), 2, dtype="f4")
        cls._textura_lut_compartida.filter = (moderngl.LINEAR, moderngl.LINEAR)
        cls._textura_lut_compartida.clamp_to_edge = True

        prog_lut = ctx.program(
            vertex_shader=LUT_VERTEX_SHADER,
            fragment_shader=LUT_FRAGMENT_SHADER,
        )
        vertices_quad = np.array([-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, -1.0, 1.0, 1.0, -1.0, 1.0, 1.0], dtype='f4')
        vbo = ctx.buffer(vertices_quad.tobytes())
        vao = ctx.vertex_array(prog_lut, [(vbo, '2f', 'in_position')])

        fbo_lut = ctx.framebuffer(color_attachments=[cls._textura_lut_compartida])
        fbo_lut.use()
        vao.render(mode=moderngl.TRIANGLES)

        fbo_lut.release()
        vbo.release()
        vao.release()
        prog_lut.release()

    def cargar(self,ctx):

        Sky.inicializar_lut_globlal(ctx)

        #Proyectar HDR en textura Cubemap

        prog_proyeccion = ctx.program(
            vertex_shader=CUBEMAP_VERTEX_SHADER,
            fragment_shader=CUBEMAP_FRAGMENT_SHADER,
        )

        vertices_cubo = CUBO
        vbo = ctx.buffer(vertices_cubo.tobytes())
        vao = ctx.vertex_array(prog_proyeccion, [(vbo, '3f', 'in_position')])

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

        self.textura_hdr_2d.use(location=0)
        if "u_mapa_equirectangular" in prog_proyeccion:
            prog_proyeccion["u_mapa_equirectangular"] = 0

        viejas_dimensiones = ctx.viewport
        ctx.viewport = (0, 0, self.tam_cara, self.tam_cara)

        # Creamos un FBO con una textura 2D limpia para capturar el renderizado sin errores de attachment
        textura_fbo_aux = ctx.texture((self.tam_cara, self.tam_cara), 3, dtype="f4")
        fbo_render = ctx.framebuffer(color_attachments=[textura_fbo_aux])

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
        self.textura_hdri_cubo =ctx.texture_cube(
            size=(self.tam_cara, self.tam_cara),
            components=3,
            data=datos_6_caras,
            dtype="f4"
        )
        self.textura_hdri_cubo.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.textura_hdri_cubo.build_mipmaps()

        # Limpieza estricta de recursos intermedios
        ctx.viewport = viejas_dimensiones
        fbo_render.release()
        textura_fbo_aux.release()
        vbo.release()
        vao.release()
        prog_proyeccion.release()
        print("Paso 1 completado: Cubemap nativo generado con éxito.")

        #Crear imagenes filtradas

        prog_filtro = ctx.program(
            vertex_shader=FILTRO_VERTEX_SHADER,
            fragment_shader=FILTRO_FRAGMENT_SHADER,
        )

        vertices_cubo = CUBO
        vbo = ctx.buffer(vertices_cubo.tobytes())
        vao = ctx.vertex_array(prog_filtro, [(vbo, '3f', 'in_position')])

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

        viejas_dimensiones = ctx.viewport

        # Creamos una NUEVA textura de cubo para almacenar los niveles pre-filtrados sin romper la anterior
        self.textura_hdri_especular = ctx.texture_cube(
            size=(self.tam_cara, self.tam_cara),
            components=3,
            dtype="f4"
        )
        self.textura_hdri_especular.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.textura_hdri_especular.build_mipmaps()

        # Creamos un FBO auxiliar para realizar las pasadas de renderizado
        textura_fbo_aux = ctx.texture((self.tam_cara, self.tam_cara), 3, dtype="f4")
        fbo_filtro = ctx.framebuffer(color_attachments=[textura_fbo_aux])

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
        self.textura_hdri_especular = ctx.texture_cube(
            size=(self.tam_cara, self.tam_cara),
            components=3,
            data=datos_filtrados,
            dtype="f4"
        )
        self.textura_hdri_especular.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        self.textura_hdri_especular.build_mipmaps()

        # Liberación estricta y restauración del entorno de trabajo
        ctx.viewport = viejas_dimensiones
        fbo_filtro.release()
        textura_fbo_aux.release()
        vbo.release()
        vao.release()
        prog_filtro.release()
        print("Paso 4 completado: Mipmaps pre-filtrados generados de forma independiente.")

        self.inicializado = True
        self.crear_imagen_desde_sky_cube()

    def vincular (self,programa,slot_cubemap = 4, slot_lut=5):

        if not self.inicializado:
            return
        if self.textura_hdri_cubo:
            self.textura_hdri_cubo.use(location=slot_cubemap)
        if Sky._textura_lut_compartida:
            Sky._textura_lut_compartida.use(location=slot_lut)

        if 'u_usar_ibl' in programa:
            programa['u_usar_ibl'] = 1

    def crear_imagen_desde_sky_cube( self,ancho_max=150):
        if not hasattr(self, 'textura_hdr_2d') or not self.textura_hdr_2d:
            return

        ancho_tex, alto_tex = self.textura_hdr_2d.size

        # 1. CORRECCIÓN: Quitamos 'components=3' porque da error en texturas 2D
        bytes_gpu = self.textura_hdr_2d.read()

        # 2. Detectamos automáticamente si es RGB o RGBA según el número de canales de la textura
        # (ModernGL guarda esto en el atributo 'components' de la textura)
        canales = self.textura_hdr_2d.components  # Suele ser 3 para RGB o 4 para RGBA

        # 3. Reconstruimos el array con el número de canales correcto
        img_np = np.frombuffer(bytes_gpu, dtype=np.float32).reshape((alto_tex, ancho_tex, canales))

        # Si tiene 4 canales (RGBA), nos quedamos solo con los 3 primeros (RGB) para cv2 y QImage
        if canales == 4:
            img_np = img_np[:, :, :3]

        # 4. Invertimos verticalmente (OpenGL vs PySide)
        img_np = np.flipud(img_np)

        # 5. Redimensionamos manteniendo proporción panorámica
        ratio = ancho_max / float(ancho_tex)
        alto_max = int(alto_tex * ratio)
        img_pequena = cv2.resize(img_np, (ancho_max, alto_max), interpolation=cv2.INTER_AREA)

        # 6. Mapeo de tonos Reinhard + Gamma 2.2
        img_tonemapped = img_pequena / (img_pequena + 1.0)
        img_gamma = np.power(img_tonemapped, 1.0 / 2.2)
        img_8bit = np.clip(img_gamma * 255.0, 0, 255).astype(np.uint8)

        # 7. Guardamos en la variable interna (asegúrate de que el nombre coincide con el panel)
        bytes_por_linea = 3 * ancho_max
        q_img = QImage(img_8bit.data, ancho_max, alto_max, bytes_por_linea, QImage.Format_RGB888)

        # Guardamos la miniatura en la propiedad que buscará la interfaz
        self.imagen_hdr = QPixmap.fromImage(q_img.copy())
