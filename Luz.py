import numpy as np
import math
import pyrr
class LuzBase:
    def __init__(self,nombre,tipo_id):
        self.nombre = nombre
        self.tipo_luz =tipo_id
        self.posicion = (0.0,0.0,0.0)
        self.color = (1.0,1.0,1.0)
        self.tipo ="luz"
        self.intensidad = 1
        self.textura_sombra = None
        self.shadow_fbo = None
        self.mat_espacio_luz = pyrr.matrix44.create_identity()
class LuzPuntual(LuzBase):
    def __init__(self,nombre):
        super().__init__(nombre,tipo_id=1)


class LuzFoco(LuzBase):
    def __init__(self,nombre):
        super().__init__(nombre,tipo_id=2)
        self.rotacion = np.array([0.0,0.0,0.0],dtype='f4')
        self.corte_interno = 0.15
        self.corte_externo = 22.0
        self.angulo_x = 0.0
        self.angulo_y = 0.0
        self.direccion = np.array([0.0,0.0,-0.1],dtype='f4')





    def actualizar_direccion(self):

        rad_x = math.radians(self.rotacion[0])
        rad_y = math.radians(self.rotacion[1])
        rad_z = math.radians(self.rotacion[2])

        matriz_rotacion = pyrr.matrix44.create_from_eulers([rad_x,rad_y,rad_z],dtype='f4')

        direccion_base = pyrr.Vector3([0.0,0.0,-1.0],dtype='f4')
        direccion_rot = pyrr.matrix44.apply_to_vector(matriz_rotacion,direccion_base)

        self.direccion = np.array(direccion_rot,dtype='f4')
        self.direccion /= np.linalg.norm(self.direccion)


    def  crear_mat_luz(self):
        #creacion de la matriz de la luz para la proyeccion de sombras
        fov_grados = self.corte_externo * 2.0
        aspecto = 1.0

        mat_proj_luz = pyrr.matrix44.create_perspective_projection(fov_grados,aspecto,3,100.0,dtype='f4')
        target = self.posicion + self.direccion
        up_vector = np.array([0.0,1.0,0.0],dtype='f4')

        if abs (self.direccion[1]) > 0.99:
            up_vector = np.array([0.0,0.0,-1.0],dtype='f4')

        mat_vista_luz = pyrr.matrix44.create_look_at(self.posicion,target,up_vector,dtype='f4')

        self.mat_espacio_luz = pyrr.matrix44.multiply(mat_vista_luz,mat_proj_luz).astype('f4')




class LuzDireccional(LuzBase):
    def __init__(self,nombre):
        super().__init__(nombre,tipo_id=3)
        self.direccion = np.array([0.0,0.0,-1.0],dtype='f4')
        self.rotacion = np.array([0.0, 0.0, 0.0], dtype='f4')





    def crear_mat_luz(self):

        rango = 10.0
        res_mapa_sombra = 2048.0
        world_texel_size = (rango * 2.0)/ res_mapa_sombra
        dir_luz_norm = self.direccion/np.linalg.norm(self.direccion)

        pos_luz = - dir_luz_norm * 20

        pos_luz[0]= math.floor(pos_luz[0]/world_texel_size)*world_texel_size
        pos_luz[1]= math.floor(pos_luz[1]/world_texel_size)*world_texel_size
        pos_luz[2]= math.floor(pos_luz[2]/world_texel_size)*world_texel_size

        mat_vista_luz = pyrr.matrix44.create_look_at(pos_luz,np.array([0.0,0.0,0.0],dtype='f4'),np.array([0.0,1.0,0.0],dtype='f4'))

        mat_proyeccion_luz = pyrr.matrix44.create_orthogonal_projection_matrix(
            -rango,rango,-rango,rango,0.1,100.0,dtype='f4'
        )
        self.mat_espacio_luz = pyrr.matrix44.multiply(mat_vista_luz,mat_proyeccion_luz).astype('f4')

    def actualizar_direccion(self):

        rad_x = math.radians(self.rotacion[0])
        rad_y = math.radians(self.rotacion[1])
        rad_z = math.radians(self.rotacion[2])

        matriz_rotacion = pyrr.matrix44.create_from_eulers([rad_x,rad_y,rad_z],dtype='f4')

        direccion_base = pyrr.Vector3([0.0,0.0,-1.0],dtype='f4')
        direccion_rot = pyrr.matrix44.apply_to_vector(matriz_rotacion,direccion_base)

        self.direccion = np.array(direccion_rot,dtype='f4')
        self.direccion /= np.linalg.norm(self.direccion)



