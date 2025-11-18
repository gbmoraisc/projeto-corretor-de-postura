# config.py
"""
Arquivo central de configurações da aplicação.
"""

# --- ATENÇÃO: MODIFIQUE AQUI ---
# O IP da sua ESP32, com a PORTA :81/stream
ESP32_STREAM_URL = "http://192.168.0.134:81/stream"
# -------------------------------

# --- Constantes Globais de Calibração ---
CALIBRATION_FILE = "calibracao.json"

# --- Constantes de Detecção (MediaPipe) ---
FRAME_THRESHOLD = 30        # Frames para segurar uma pose/erro
VISIBILITY_THRESHOLD = 0.7  # Confiança mínima do MediaPipe

# Tempo em segundos que o usuário precisa manter uma postura errada antes que o aviso apareça.
POSTURE_ERROR_HOLD_TIME_SEC = 0.75

# (Quanto tempo para segurar um gesto antes da animação aparecer)
GESTURE_HOLD_TIME_SEC = 0.75 # (1.0 segundo)
# -----------------------------------------

# (Pausa entre os "beeps" contínuos)
SOUND_LOOP_GAP_SEC = 0.2 # (200ms de pausa entre os sons)