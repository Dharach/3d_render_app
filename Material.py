import numpy as np
class Material:
    def __init__(self,nombre):
        self.nombre = nombre
        self.color =np.array([1.0,1.0,1.0],dtype="f4")
        self.albedo = None
        self.ruta_albedo = None
        self.tiene_albedo = False

        self.normal = None
        self.tiene_normal = False
        self.ruta_normal = None

        self.roughness = 0.5
        self.metallic = 0.3