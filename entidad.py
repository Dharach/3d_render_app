import numpy as np
import pyrr
import moderngl
#Clase que contiene la informacion de los modelos 3D
class Entidad:
    def __init__(self,nombre_geo,nombre):
        self.nombre_geo = nombre_geo
        self.ruta = None
        self.nombre = nombre
        self.material = None
        self.tiene_material = False
        self.tipo = "geo"

        self.ultima_m_model = pyrr.matrix44.create_identity(dtype='f4')
        self.posicion = np.array([0.0,0.0,0.0],dtype='f4')
        self.rotacion = np.array([0.0,0.0,0.0],dtype='f4')
        self.escala = np.array([1.0,1.0,1.0],dtype='f4')

        self.color = np.array([0.7,0.7,0.07],dtype='f4')
        self.is_selected = False

        self.m_model = pyrr.matrix44.create_identity(dtype='f4')

    def actualizar_matriz(self):
        m_rot = pyrr.matrix44.create_from_eulers(np.radians(self.rotacion),dtype='f4')
        m_trans = pyrr.matrix44.create_from_translation(self.posicion,dtype='f4')
        m_esc = pyrr.matrix44.create_from_scale(self.escala,dtype='f4')

        self.m_model = pyrr.matrix44.multiply(m_esc,m_rot)
        self.m_model = pyrr.matrix44.multiply(self.m_model,m_trans)

        self.ultima_m_model = self.m_model

        return self.m_model

