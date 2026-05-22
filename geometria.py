import numpy as np

CUBO_DATOS = np.array([
    # Cara Frontal (Todas sus normales apuntan perpendicularmente hacia el eje +Z)
    -0.5, -0.5, 0.5, 0.0, 0.0, 1.0,
    0.5, -0.5, 0.5, 0.0, 0.0, 1.0,
    0.5, 0.5, 0.5, 0.0, 0.0, 1.0,
    -0.5, -0.5, 0.5, 0.0, 0.0, 1.0,
    0.5, 0.5, 0.5, 0.0, 0.0, 1.0,
    -0.5, 0.5, 0.5, 0.0, 0.0, 1.0,

    # Cara Trasera (Todas sus normales apuntan hacia el eje -Z en profundidad)
    -0.5, -0.5, -0.5, 0.0, 0.0, -1.0,
    0.5, -0.5, -0.5, 0.0, 0.0, -1.0,
    0.5, 0.5, -0.5, 0.0, 0.0, -1.0,
    -0.5, -0.5, -0.5, 0.0, 0.0, -1.0,
    0.5, 0.5, -0.5, 0.0, 0.0, -1.0,
    -0.5, 0.5, -0.5, 0.0, 0.0, -1.0,

    # Cara Izquierda (Todas sus normales apuntan hacia el eje lateral -X)
    -0.5, 0.5, 0.5, -1.0, 0.0, 0.0,
    -0.5, 0.5, -0.5, -1.0, 0.0, 0.0,
    -0.5, -0.5, -0.5, -1.0, 0.0, 0.0,
    -0.5, 0.5, 0.5, -1.0, 0.0, 0.0,
    -0.5, -0.5, -0.5, -1.0, 0.0, 0.0,
    -0.5, -0.5, 0.5, -1.0, 0.0, 0.0,

    # Cara Derecha (Todas sus normales apuntan hacia el eje lateral +X)
    0.5, 0.5, 0.5, 1.0, 0.0, 0.0,
    0.5, 0.5, -0.5, 1.0, 0.0, 0.0,
    0.5, -0.5, -0.5, 1.0, 0.0, 0.0,
    0.5, 0.5, 0.5, 1.0, 0.0, 0.0,
    0.5, -0.5, -0.5, 1.0, 0.0, 0.0,
    0.5, -0.5, 0.5, 1.0, 0.0, 0.0,

    # Cara Superior (Todas sus normales apuntan verticalmente hacia el cielo +Y)
    -0.5, 0.5, -0.5, 0.0, 1.0, 0.0,
    0.5, 0.5, -0.5, 0.0, 1.0, 0.0,
    0.5, 0.5, 0.5, 0.0, 1.0, 0.0,
    -0.5, 0.5, -0.5, 0.0, 1.0, 0.0,
    0.5, 0.5, 0.5, 0.0, 1.0, 0.0,
    -0.5, 0.5, 0.5, 0.0, 1.0, 0.0,

    # Cara Inferior (Todas sus normales apuntan verticalmente hacia el suelo -Y)
    -0.5, -0.5, -0.5, 0.0, -1.0, 0.0,
    0.5, -0.5, -0.5, 0.0, -1.0, 0.0,
    0.5, -0.5, 0.5, 0.0, -1.0, 0.0,
    -0.5, -0.5, -0.5, 0.0, -1.0, 0.0,
    0.5, -0.5, 0.5, 0.0, -1.0, 0.0,
    -0.5, -0.5, 0.5, 0.0, -1.0, 0.0
], dtype='f4')

PIRAMIDE_DATOS = np.array([
    # Cara Frontal (Triángulo) - Normal apuntando hacia el frente y arriba
     0.0,  0.5,  0.0,   0.0,  0.447,  0.894,  # Cúspide
    -0.5, -0.5,  0.5,   0.0,  0.447,  0.894,  # Esquina inferior izquierda
     0.5, -0.5,  0.5,   0.0,  0.447,  0.894,  # Esquina inferior derecha

    # Cara Derecha (Triángulo) - Normal hacia la derecha y arriba
     0.0,  0.5,  0.0,   0.894,  0.447,  0.0,
     0.5, -0.5,  0.5,   0.894,  0.447,  0.0,
     0.5, -0.5, -0.5,   0.894,  0.447,  0.0,

    # Cara Trasera (Triángulo) - Normal hacia el fondo y arriba
     0.0,  0.5,  0.0,   0.0,  0.447, -0.894,
     0.5, -0.5, -0.5,   0.0,  0.447, -0.894,
    -0.5, -0.5, -0.5,   0.0,  0.447, -0.894,

    # Cara Izquierda (Triángulo) - Normal hacia la izquierda y arriba
     0.0,  0.5,  0.0,  -0.894,  0.447,  0.0,
    -0.5, -0.5, -0.5,  -1.0,  0.447,  0.0,
    -0.5, -0.5,  0.5,  -1.0,  0.447,  0.0,

    # Base Cuadrada (Triángulo 1) - Normal hacia el suelo (-Y)
    -0.5, -0.5, -0.5,   0.0, -1.0,  0.0,
     0.5, -0.5, -0.5,   0.0, -1.0,  0.0,
     0.5, -0.5,  0.5,   0.0, -1.0,  0.0,

    # Base Cuadrada (Triángulo 2) - Normal hacia el suelo (-Y)
    -0.5, -0.5, -0.5,   0.0, -1.0,  0.0,
     0.5, -0.5,  0.5,   0.0, -1.0,  0.0,
    -0.5, -0.5,  0.5,   0.0, -1.0,  0.0
], dtype='f4')
