# posture_analyzer.py
import mediapipe as mp
import config
from posture_defines import PostureError 
import time
import numpy as np

class PostureAnalyzer:
    def __init__(self, calibrated_data):
        self.calibrated_data = calibrated_data
        
        self.VISIBILITY_THRESHOLD = config.VISIBILITY_THRESHOLD
        self.ERROR_HOLD_TIME = config.POSTURE_ERROR_HOLD_TIME_SEC
        
        self.mp_pose = mp.solutions.pose # type: ignore
        
        # --- LIMITES DE TOLERÂNCIA (o quão "frouxo" é o sistema) ---
        # (Valores aumentados para reduzir a sensibilidade)
        self.HEAD_PROJECTED_TOLERANCE = 0.03  # 3.0% de tolerância (era 1.5%)
        self.HEAD_TILT_TOLERANCE = 0.03      # 3.0% de tolerância (era 2.0%)
        self.SHOULDER_TILT_TOLERANCE = 0.04  # 4.0% de tolerância (era 2.5%)
        
        # (Tolerância da Largura dos Ombros)
        # (Dispara se a largura diminuir em 15% - era 10%)
        self.SHOULDER_HUNCH_TOLERANCE_PERCENT = 0.85 
        # --------------------------------------------------------
        
        # Temporizadores
        self._start_time_inclinacao = None
        self._start_time_cabeca_torta = None
        self._start_time_cabeca_proj = None
        self._start_time_corcunda = None 

    def reset_counters(self):
        self._start_time_inclinacao = None
        self._start_time_cabeca_torta = None
        self._start_time_cabeca_proj = None
        self._start_time_corcunda = None 

    def _distancia_2d(self, p1, p2, w, h):
        """Função auxiliar para calcular a largura dos ombros em pixels."""
        p1_px = np.array([p1.x * w, p1.y * h])
        p2_px = np.array([p2.x * w, p2.y * h])
        return np.linalg.norm(p1_px - p2_px)

    def analyze(self, landmarks_2d, w, h): 
        mensagens_codigos = [] 
        current_time = time.time() 

        # --- Bloco 1: Ombros desalinhados ---
        try:
            ombro_dir_2d = landmarks_2d[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
            ombro_esq_2d = landmarks_2d[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value]
            if (ombro_dir_2d.visibility > self.VISIBILITY_THRESHOLD and ombro_esq_2d.visibility > self.VISIBILITY_THRESHOLD):
                
                inclinacao_ombros_norm = abs(ombro_dir_2d.y - ombro_esq_2d.y)
                
                # Usa (Base Calibrada + Tolerância AUMENTADA)
                limite_pessoal = self.calibrated_data["neutral_incline_y_norm"] + self.SHOULDER_TILT_TOLERANCE
                
                if inclinacao_ombros_norm > limite_pessoal:
                    if self._start_time_inclinacao is None:
                        self._start_time_inclinacao = current_time
                    elif (current_time - self._start_time_inclinacao) > self.ERROR_HOLD_TIME:
                        mensagens_codigos.append(PostureError.SHOULDER_MISALIGNED)
                else:
                    self._start_time_inclinacao = None
            else:
                self._start_time_inclinacao = None
        except Exception:
            self._start_time_inclinacao = None
            pass

        # --- Bloco 1.5: Cabeça Torta ---
        try:
            orelha_dir_2d = landmarks_2d[self.mp_pose.PoseLandmark.RIGHT_EAR.value]
            orelha_esq_2d = landmarks_2d[self.mp_pose.PoseLandmark.LEFT_EAR.value]
            if (orelha_dir_2d.visibility > self.VISIBILITY_THRESHOLD and orelha_esq_2d.visibility > self.VISIBILITY_THRESHOLD):
                
                inclinacao_cabeca_norm = abs(orelha_dir_2d.y - orelha_esq_2d.y)
                
                # Usa (Base Calibrada + Tolerância AUMENTADA)
                limite_pessoal = self.calibrated_data["neutral_head_tilt_y_norm"] + self.HEAD_TILT_TOLERANCE

                if inclinacao_cabeca_norm > limite_pessoal:
                    if self._start_time_cabeca_torta is None:
                        self._start_time_cabeca_torta = current_time
                    elif (current_time - self._start_time_cabeca_torta) > self.ERROR_HOLD_TIME:
                        mensagens_codigos.append(PostureError.HEAD_TILT)
                else:
                    self._start_time_cabeca_torta = None
            else:
                self._start_time_cabeca_torta = None
        except Exception:
            self._start_time_cabeca_torta = None
            pass

        # --- Bloco 2: Cabeça Projetada ---
        try:
            orelha_esq_2d = landmarks_2d[self.mp_pose.PoseLandmark.LEFT_EAR.value]
            orelha_dir_2d = landmarks_2d[self.mp_pose.PoseLandmark.RIGHT_EAR.value]
            ombro_esq_2d = landmarks_2d[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value]
            ombro_dir_2d = landmarks_2d[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
            if (orelha_esq_2d.visibility > self.VISIBILITY_THRESHOLD and orelha_dir_2d.visibility > self.VISIBILITY_THRESHOLD and
                ombro_esq_2d.visibility > self.VISIBILITY_THRESHOLD and ombro_dir_2d.visibility > self.VISIBILITY_THRESHOLD):
                
                x_orelha_media = (orelha_esq_2d.x + orelha_dir_2d.x) / 2
                x_ombro_media = (ombro_esq_2d.x + ombro_dir_2d.x) / 2
                projecao_cabeca_x = abs(x_ombro_media - x_orelha_media)
                
                # Usa (Base Calibrada + Tolerância AUMENTADA)
                limite_pessoal = self.calibrated_data["neutral_head_x_diff_norm"] + self.HEAD_PROJECTED_TOLERANCE
                
                if projecao_cabeca_x > limite_pessoal:
                    if self._start_time_cabeca_proj is None:
                        self._start_time_cabeca_proj = current_time
                    elif (current_time - self._start_time_cabeca_proj) > self.ERROR_HOLD_TIME:
                        mensagens_codigos.append(PostureError.HEAD_PROJECTED)
                else:
                    self._start_time_cabeca_proj = None
            else:
                self._start_time_cabeca_proj = None
        except Exception:
            self._start_time_cabeca_proj = None
            pass
            
        # --- BLOCO 3: Postura Corcunda ---
        try:
            ombro_dir_2d = landmarks_2d[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
            ombro_esq_2d = landmarks_2d[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value]
            
            if (ombro_dir_2d.visibility > self.VISIBILITY_THRESHOLD and ombro_esq_2d.visibility > self.VISIBILITY_THRESHOLD):
                
                largura_ideal_px = self.calibrated_data["neutral_shoulder_width_px"]
                largura_atual_px = self._distancia_2d(ombro_esq_2d, ombro_dir_2d, w, h)
                
                # Usa (Base Calibrada * Tolerância AUMENTADA)
                limite_pessoal_px = largura_ideal_px * self.SHOULDER_HUNCH_TOLERANCE_PERCENT
                
                if largura_atual_px < limite_pessoal_px:
                    if self._start_time_corcunda is None:
                        self._start_time_corcunda = current_time
                    elif (current_time - self._start_time_corcunda) > self.ERROR_HOLD_TIME:
                        mensagens_codigos.append(PostureError.SHOULDER_HUNCH)
                else:
                    self._start_time_corcunda = None
            else:
                self._start_time_corcunda = None
        except Exception:
            self._start_time_corcunda = None
            pass
        
        return mensagens_codigos