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




class LuzDireccional(LuzBase):
    def __init__(self,nombre):
        super().__init__(nombre,tipo_id=3)
        self.direccion = np.array([0.0,0.0,-1.0],dtype='f4')
        self.rotacion = np.array([0.0, 0.0, 0.0], dtype='f4')

    def actualizar_direccion(self):

        rad_x = math.radians(self.rotacion[0])
        rad_y = math.radians(self.rotacion[1])
        rad_z = math.radians(self.rotacion[2])

        matriz_rotacion = pyrr.matrix44.create_from_eulers([rad_x,rad_y,rad_z],dtype='f4')

        direccion_base = pyrr.Vector3([0.0,0.0,-1.0],dtype='f4')
        direccion_rot = pyrr.matrix44.apply_to_vector(matriz_rotacion,direccion_base)

        self.direccion = np.array(direccion_rot,dtype='f4')
        self.direccion /= np.linalg.norm(self.direccion)

