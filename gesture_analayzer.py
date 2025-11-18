# gesture_analyzer.py
import numpy as np
import mediapipe as mp
from posture_defines import Gesture 
import config 
import time   

mp_pose = mp.solutions.pose # type: ignore

class GestureAnalyzer:
    def __init__(self, calibrated_data):
        self.VISIBILITY_THRESHOLD = config.VISIBILITY_THRESHOLD
        
        self.HOLD_TIME = config.GESTURE_HOLD_TIME_SEC
        self._start_time_cinema = None
        self._start_time_think = None
        self._start_time_naogrita = None

        # Carrega as distâncias calibradas (com novos multiplicadores)
        self.calibrated_distances = self._calcular_distancias_calibradas(calibrated_data) 
        
        print(f"--- GestureAnalyzer Carregado (eye_dist: {calibrated_data.get('eye_dist_px', 0):.2f}px) ---")
        print(f"Distância 'Think' (Dedo-Orelha): < {self.calibrated_distances['think_orelha']:.2f}px")
        print(f"Distância 'NaoGrita' (Dedo-Boca): < {self.calibrated_distances['naogrita_dedo_boca']:.2f}px")


    def _calcular_distancias_calibradas(self, calibrated_data):
        eye_dist = calibrated_data.get("eye_dist_px", 30.0) 
        distances = {
            # --- MODIFICADO: Aumentamos a tolerância (era 2.2) ---
            "think_orelha": eye_dist * 3.0,
            
            # --- MODIFICADO: Aumentamos a tolerância (era 1.8) ---
            "naogrita_dedo_boca": eye_dist * 2.2,
        }
        return distances

    def _distancia_2d(self, p1, p2, w, h):
        p1_px = np.array([p1.x * w, p1.y * h])
        p2_px = np.array([p2.x * w, p2.y * h])
        return np.linalg.norm(p1_px - p2_px)

    def _detectar_cinema(self, landmarks_2d, h, w):
        try:
            punho_dir = landmarks_2d[mp_pose.PoseLandmark.RIGHT_WRIST.value]
            ombro_dir = landmarks_2d[mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
            punho_esq = landmarks_2d[mp_pose.PoseLandmark.LEFT_WRIST.value]
            ombro_esq = landmarks_2d[mp_pose.PoseLandmark.LEFT_SHOULDER.value]
            if (punho_dir.visibility > self.VISIBILITY_THRESHOLD and
                ombro_dir.visibility > self.VISIBILITY_THRESHOLD and
                punho_esq.visibility > self.VISIBILITY_THRESHOLD and
                ombro_esq.visibility > self.VISIBILITY_THRESHOLD):
                cond_dir_up = punho_dir.y < ombro_dir.y
                cond_esq_up = punho_esq.y < ombro_esq.y
                if cond_dir_up and cond_esq_up:
                    return True
        except Exception: pass
        return False

    def _detectar_thinkaboutit(self, landmarks_2d, h, w):
        try:
            indicador_dir = landmarks_2d[mp_pose.PoseLandmark.RIGHT_INDEX.value]
            orelha_dir = landmarks_2d[mp_pose.PoseLandmark.RIGHT_EAR.value] 
            indicador_esq = landmarks_2d[mp_pose.PoseLandmark.LEFT_INDEX.value]
            orelha_esq = landmarks_2d[mp_pose.PoseLandmark.LEFT_EAR.value] 

            limite_dist = self.calibrated_distances["think_orelha"]

            if (indicador_dir.visibility > self.VISIBILITY_THRESHOLD and
                orelha_dir.visibility > self.VISIBILITY_THRESHOLD):
                dist_dedo_orelha = self._distancia_2d(indicador_dir, orelha_dir, w, h)
                if dist_dedo_orelha < limite_dist:
                    return True
                    
            if (indicador_esq.visibility > self.VISIBILITY_THRESHOLD and
                orelha_esq.visibility > self.VISIBILITY_THRESHOLD):
                dist_dedo_orelha = self._distancia_2d(indicador_esq, orelha_esq, w, h)
                if dist_dedo_orelha < limite_dist:
                    return True
        except Exception: pass
        return False

    def _detectar_naogrita(self, landmarks_2d, h, w):
        """
        --- LÓGICA MODIFICADA ---
        Agora checa a distância do dedo indicador para os CANTOS da boca (esquerdo ou direito),
        o que é uma "área de acerto" muito maior e mais fácil.
        """
        try:
            indicador_dir = landmarks_2d[mp_pose.PoseLandmark.RIGHT_INDEX.value]
            indicador_esq = landmarks_2d[mp_pose.PoseLandmark.LEFT_INDEX.value]
            boca_esq = landmarks_2d[mp_pose.PoseLandmark.MOUTH_LEFT.value]
            boca_dir = landmarks_2d[mp_pose.PoseLandmark.MOUTH_RIGHT.value]
            
            if not (boca_esq.visibility > self.VISIBILITY_THRESHOLD and boca_dir.visibility > self.VISIBILITY_THRESHOLD):
                return False 

            # Posição em pixels dos cantos da boca
            boca_esq_px = np.array([boca_esq.x * w, boca_esq.y * h])
            boca_dir_px = np.array([boca_dir.x * w, boca_dir.y * h])
            
            limite_dist = self.calibrated_distances["naogrita_dedo_boca"]

            # Checa o DEDO DIREITO contra os dois cantos da boca
            if (indicador_dir.visibility > self.VISIBILITY_THRESHOLD):
                indicador_dir_px = np.array([indicador_dir.x * w, indicador_dir.y * h])
                dist_esq = np.linalg.norm(indicador_dir_px - boca_esq_px)
                dist_dir = np.linalg.norm(indicador_dir_px - boca_dir_px)
                
                if dist_esq < limite_dist or dist_dir < limite_dist: 
                    return True

            # Checa o DEDO ESQUERDO contra os dois cantos da boca
            if (indicador_esq.visibility > self.VISIBILITY_THRESHOLD):
                indicador_esq_px = np.array([indicador_esq.x * w, indicador_esq.y * h])
                dist_esq = np.linalg.norm(indicador_esq_px - boca_esq_px)
                dist_dir = np.linalg.norm(indicador_esq_px - boca_dir_px)
                
                if dist_esq < limite_dist or dist_dir < limite_dist:
                    return True
        except Exception: pass
        return False

    def process(self, landmarks_2d, h, w):
        """
        Processa os gestos e retorna um CÓDIGO de gesto.
        A prioridade foi mantida (NaoGrita > Think > Cinema).
        """
        current_time = time.time()
        
        is_cinema = self._detectar_cinema(landmarks_2d, h, w)
        is_think = self._detectar_thinkaboutit(landmarks_2d, h, w)
        is_naogrita = self._detectar_naogrita(landmarks_2d, h, w)
        
        # Prioridade 1: NaoGrita
        if is_naogrita:
            if self._start_time_naogrita is None: self._start_time_naogrita = current_time
            self._start_time_cinema, self._start_time_think = None, None
            if (current_time - self._start_time_naogrita) > self.HOLD_TIME:
                return Gesture.NAO_GRITA
        else:
            self._start_time_naogrita = None 

        # Prioridade 2: ThinkAboutIt
        if is_think:
            if self._start_time_think is None: self._start_time_think = current_time
            self._start_time_cinema, self._start_time_naogrita = None, None
            if (current_time - self._start_time_think) > self.HOLD_TIME:
                return Gesture.THINK_ABOUT_IT
        else:
            self._start_time_think = None

        # Prioridade 3: Cinema
        if is_cinema:
            if self._start_time_cinema is None: self._start_time_cinema = current_time
            self._start_time_think, self._start_time_naogrita = None, None
            if (current_time - self._start_time_cinema) > self.HOLD_TIME:
                return Gesture.CINEMA
        else:
            self._start_time_cinema = None
            
        return Gesture.NONE