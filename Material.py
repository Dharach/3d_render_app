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
        self.mapa_roughness = None
        self.ruta_mapa_roughness = None
        self.tiene_mapa_roughness = False

        self.metallic = 0.3
        self.mapa_metallic = None
        self.ruta_mapa_metallic = None
        self.tiene_mapa_metallic = False