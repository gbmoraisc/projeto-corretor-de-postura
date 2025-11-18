# posture_defines.py
"""
Arquivo central para definir os "sinais" (códigos de erro e gestos) do sistema.
"""

class PostureError:
    """Códigos para erros de postura detectados."""
    NONE = 0
    # Erros de Alinhamento Lateral
    SHOULDER_MISALIGNED = 1 # Ombros desalinhados
    HEAD_TILT = 2             # Cabeça torta

    # Erros de Projeção Frontal
    HEAD_PROJECTED = 3        # Cabeça projetada
    SHOULDER_HUNCH = 4        # <--- NOVO SINAL (Postura Corcunda)

class Gesture:
    """Códigos para gestos de animação detectados."""
    NONE = 0
    CINEMA = 1
    THINK_ABOUT_IT = 2
    NAO_GRITA = 3