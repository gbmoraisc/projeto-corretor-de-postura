# calibracao.py
import cv2
import numpy as np
import mediapipe as mp
import json
import winsound
import config
import time

class Calibrator:
    def __init__(self):
        self.mp_pose = mp.solutions.pose # type: ignore
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5, 
            min_tracking_confidence=0.5
        )
        self.CALIBRATION_FILE = config.CALIBRATION_FILE
        self.VIS_THRESHOLD = 0.8 

    def _distancia_2d(self, p1, p2, w, h):
        p1_px = np.array([p1.x * w, p1.y * h])
        p2_px = np.array([p2.x * w, p2.y * h])
        return np.linalg.norm(p1_px - p2_px)

    def _capture_snapshot_data(self, landmarks_2d, w, h):
        """
        Captura os dados da postura ATUAL (1 frame).
        """
        try:
            olho_esq_2d = landmarks_2d[self.mp_pose.PoseLandmark.LEFT_EYE.value]
            olho_dir_2d = landmarks_2d[self.mp_pose.PoseLandmark.RIGHT_EYE.value]
            ombro_esq_2d = landmarks_2d[self.mp_pose.PoseLandmark.LEFT_SHOULDER.value]
            ombro_dir_2d = landmarks_2d[self.mp_pose.PoseLandmark.RIGHT_SHOULDER.value]
            orelha_esq_2d = landmarks_2d[self.mp_pose.PoseLandmark.LEFT_EAR.value]
            orelha_dir_2d = landmarks_2d[self.mp_pose.PoseLandmark.RIGHT_EAR.value]

            vis_olhos = olho_esq_2d.visibility > self.VIS_THRESHOLD and olho_dir_2d.visibility > self.VIS_THRESHOLD
            vis_ombros = ombro_esq_2d.visibility > self.VIS_THRESHOLD and ombro_dir_2d.visibility > self.VIS_THRESHOLD
            vis_orelhas = orelha_esq_2d.visibility > self.VIS_THRESHOLD and orelha_dir_2d.visibility > self.VIS_THRESHOLD

            if not (vis_olhos and vis_ombros and vis_orelhas):
                return None, ["- POSICIONE-SE DE FRENTE", "- ENQUADRE OMBROS E ROSTO", "- ADICIONE LUZ !"]

            # Calcula todas as métricas
            eye_dist = self._distancia_2d(olho_esq_2d, olho_dir_2d, w, h)
            incline_y = abs(ombro_esq_2d.y - ombro_dir_2d.y)
            head_tilt_y = abs(orelha_esq_2d.y - orelha_dir_2d.y)
            x_orelha_media = (orelha_esq_2d.x + orelha_dir_2d.x) / 2
            x_ombro_media = (ombro_esq_2d.x + ombro_dir_2d.x) / 2
            head_x_diff_norm = abs(x_ombro_media - x_orelha_media)
            
            # --- NOVO: Mede a largura dos ombros em pixels ---
            shoulder_width = self._distancia_2d(ombro_esq_2d, ombro_dir_2d, w, h)
            # -----------------------------------------------

            data = {
                "eye_dist_px": eye_dist,
                "neutral_incline_y_norm": incline_y,
                "neutral_head_tilt_y_norm": head_tilt_y,
                "neutral_head_x_diff_norm": head_x_diff_norm,
                "neutral_shoulder_width_px": shoulder_width # <--- NOVO DADO
            }
            return data, [] 
        
        except Exception:
            return None, ["PROCURANDO CORPO..."]

    def run(self):
        print("--- INICIANDO CALIBRACAO (MODO MEDIA) ---")
        print("Sente-se reto e mantenha a pose por 5 segundos.")
        print(f"Tentando conectar ao stream: {config.ESP32_STREAM_URL}")

        cap = cv2.VideoCapture(config.ESP32_STREAM_URL)
        if not cap.isOpened():
            print(f"Erro: Nao foi possivel abrir o stream da ESP32.")
            return False
        
        print("Conexão estabelecida. Pressione 'q' para sair.")
        
        calibration_start_time = None
        CALIBRATION_HOLD_TIME_SEC = 5.0 
        
        # Listas para coletar amostras
        samples_eye_dist = []
        samples_incline_y = []
        samples_head_tilt = []
        samples_head_x_diff = []
        samples_shoulder_width = [] # <--- NOVO DADO

        while cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                print("Erro ao ler frame. Tentando reconectar...")
                cap.release()
                cap = cv2.VideoCapture(config.ESP32_STREAM_URL)
                cv2.waitKey(1000) 
                continue
            
            h, w, c = frame.shape
            image_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.pose.process(image_rgb)
            
            feedback_messages = []
            color = (0, 0, 255)
            snapshot_data = None 

            if results.pose_landmarks:
                snapshot_data, feedback_messages = self._capture_snapshot_data(
                    results.pose_landmarks.landmark, w, h
                )
            else:
                feedback_messages = ["PROCURANDO CORPO..."]

            if snapshot_data:
                color = (0, 255, 255)
                
                if calibration_start_time is None:
                    calibration_start_time = time.time()
                    # Limpa todas as listas de amostras
                    samples_eye_dist, samples_incline_y, samples_head_tilt, samples_head_x_diff, samples_shoulder_width = [], [], [], [], []
                
                elapsed_time = time.time() - calibration_start_time
                remaining_time = CALIBRATION_HOLD_TIME_SEC - elapsed_time
                
                # Coleta a amostra
                samples_eye_dist.append(snapshot_data["eye_dist_px"])
                samples_incline_y.append(snapshot_data["neutral_incline_y_norm"])
                samples_head_tilt.append(snapshot_data["neutral_head_tilt_y_norm"])
                samples_head_x_diff.append(snapshot_data["neutral_head_x_diff_norm"])
                samples_shoulder_width.append(snapshot_data["neutral_shoulder_width_px"]) # <--- NOVO DADO

                if remaining_time <= 0:
                    # Calcula a MÉDIA de todas as amostras
                    final_data = {
                        "eye_dist_px": np.mean(samples_eye_dist),
                        "neutral_incline_y_norm": np.mean(samples_incline_y),
                        "neutral_head_tilt_y_norm": np.mean(samples_head_tilt),
                        "neutral_head_x_diff_norm": np.mean(samples_head_x_diff),
                        "neutral_shoulder_width_px": np.mean(samples_shoulder_width) # <--- NOVO DADO
                    }

                    with open(self.CALIBRATION_FILE, 'w') as f:
                        json.dump(final_data, f, indent=4)
                    
                    print(f"--- CALIBRACAO 2D CONCLUIDA (Media) ---")
                    print(json.dumps(final_data, indent=4))
                    
                    winsound.Beep(1000, 500) 
                    cv2.putText(frame, "SALVO!", (w//2 - 100, h//2), 
                                cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 0), 3)
                    cv2.imshow("Calibracao Automatica", frame)
                    cv2.waitKey(1500) 
                    break 
                
                else:
                    feedback_messages = [f"POSTURA CORRETA! SEGURE... {int(remaining_time) + 1}s"]
            
            else:
                calibration_start_time = None
                color = (0, 0, 255)

            for i, msg in enumerate(feedback_messages):
                cv2.putText(frame, msg, (30, 50 + i * 40), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.9, color, 2)

            cv2.imshow("Calibracao Automatica", frame)
            
            key = cv2.waitKey(10) & 0xFF
            if key == ord('q'):
                print("Calibracao cancelada pelo usuário.")
                cap.release()
                cv2.destroyAllWindows()
                self.pose.close()
                return False
        
        cap.release()
        cv2.destroyAllWindows()
        self.pose.close() 
        return True

if __name__ == "__main__":
    calibrator = Calibrator()
    calibrator.run()