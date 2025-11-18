# postura.py
import cv2
from cv2 import INTER_AREA
import numpy as np
import mediapipe as mp
import json
import os
import tkinter as tk
from PIL import Image, ImageTk
import time
# (Não precisamos mais de threading ou winsound aqui)

from calibracao import Calibrator
from gui import AppView
import config
from posture_analayzer import PostureAnalyzer
from posture_defines import PostureError
from gesture_analayzer import GestureAnalyzer
from animation_manager import AnimationManager
from sound_manager import SoundManager # <--- Importa o novo SoundManager

# Mapeamento dos "Sinais" de Postura para Texto
ERROR_CODE_MAP = {
    PostureError.SHOULDER_MISALIGNED: "Ombros desalinhados",
    PostureError.HEAD_TILT: "Cabeca inclinada (torta)",
    PostureError.HEAD_PROJECTED: "Cabeca projetada",
    PostureError.SHOULDER_HUNCH: "Postura Corcunda"
}

class PostureApp:
    def __init__(self):
        self.WINDOW_WIDTH = 1280
        self.WINDOW_HEIGHT = 720
        self.CALIBRATION_FILE = config.CALIBRATION_FILE
        self.ESP32_STREAM_URL = config.ESP32_STREAM_URL

        self.mp_pose = mp.solutions.pose  # type: ignore
        self.pose = self.mp_pose.Pose(
            min_detection_confidence=0.5, 
            min_tracking_confidence=0.5
        )
        self.cap = None
        self.calibrated_data = {}
        
        # --- GERENCIADORES ---
        self.posture_analyzer = None
        self.gesture_analyzer = None
        self.animation_manager = AnimationManager()
        self.sound_manager = SoundManager() # <--- Inicializa
        # ---------------------

        self.exit_status = "quit"
        self.stop_loop = False

        # (A lógica de 'active_errors' foi movida para o SoundManager)

        self.window = tk.Tk()
        self.window.title("Verificador de Postura (ESP32 Stream)")
        self.view = AppView(self.window)
        self.view.recal_button.config(command=self._on_recalibrate_press)
        self.view.quit_button.config(command=self._on_quit_press)
        self.window.bind('<r>', self._on_recalibrate_press)
        self.window.bind('<q>', self._on_quit_press)


    def load_calibration_data(self):
        try:
            with open(self.CALIBRATION_FILE, 'r') as f:
                self.calibrated_data = json.load(f)
            self.posture_analyzer = PostureAnalyzer(self.calibrated_data) 
            self.gesture_analyzer = GestureAnalyzer(self.calibrated_data)
            return True
        except Exception as e:
            print(f"Erro ao carregar '{self.CALIBRATION_FILE}': {e}")
            return False

    def _processar_imagem(self, image):
        image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image_rgb.flags.writeable = False
        results = self.pose.process(image_rgb)
        image_rgb.flags.writeable = True
        image_out = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2BGR)

        h, w, c = image_out.shape
        mensagens_texto = [] 
        current_error_codes = set() # Define um set vazio

        try:
            landmarks_2d = results.pose_landmarks.landmark
            if landmarks_2d is None: raise ValueError("Nenhum landmark 2D detectado")

            cv2.putText(image_out, "MEDIAPIPE OK", (w - 200, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

            # --- LÓGICA DE POSTURA E SOM (SIMPLIFICADA) ---
            if self.posture_analyzer:
                # 1. Pega os erros deste frame
                current_error_codes = set(self.posture_analyzer.analyze(landmarks_2d, w, h))

                # 2. Apenas ATUALIZA o SoundManager com o estado atual
                self.sound_manager.update_errors(current_error_codes)

                # 3. Mapeia os códigos atuais para texto
                for code in current_error_codes:
                    if code in ERROR_CODE_MAP:
                        mensagens_texto.append(ERROR_CODE_MAP[code])
            # -------------------------------------------
            
            if self.gesture_analyzer and self.animation_manager:
                gesture_code = self.gesture_analyzer.process(landmarks_2d, h, w)
                image_out = self.animation_manager.draw_animation(gesture_code, image_out, h, w)

        except Exception:
            # Se a pessoa saiu da tela, avisa o SoundManager
            self.sound_manager.update_errors(set()) # Envia set vazio
            if self.posture_analyzer: self.posture_analyzer.reset_counters()
            cv2.putText(image_out, "!!! NENHUMA PESSOA DETECTADA !!!", (30, h - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            return image_out

        # Desenha os textos de erro na tela
        y0, dy = 30, 30
        for i, msg in enumerate(mensagens_texto):
            color = (0, 0, 255)
            cv2.putText(image_out, msg, (30, y0 + i*dy), cv2.FONT_HERSHEY_SIMPLEX, 0.8, color, 2)

        return image_out

    def _update_frame(self):
        # ... (Função idêntica, sem mudanças) ...
        if self.stop_loop: return
        if self.cap is None or not self.cap.isOpened():
            print(f"Tentando reconectar a camera: {self.ESP32_STREAM_URL}")
            self.cap = cv2.VideoCapture(self.ESP32_STREAM_URL)
            if not self.cap.isOpened():
                error_img = np.zeros((self.WINDOW_HEIGHT, self.WINDOW_WIDTH, 3), dtype=np.uint8)
                cv2.putText(error_img, f"Camera desconectada.", (50, self.WINDOW_HEIGHT // 2), cv2.FONT_HERSHEY_SIMPLEX, 2, (255, 255, 255), 3)
                cv2.putText(error_img, f"Verifique o IP: {self.ESP32_STREAM_URL}", (50, self.WINDOW_HEIGHT // 2 + 60), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 0), 2)
                img = ImageTk.PhotoImage(image=Image.fromarray(error_img))
                self.view.video_label.imgtk = img # pyright: ignore[reportAttributeAccessIssue]
                self.view.video_label.configure(image=img)
                self.window.after(1000, self._update_frame)
                return
        ret, frame = self.cap.read()
        if not ret:
            print("Erro ao ler frame do stream.")
            self.cap.release()
            self.cap = None 
            self.window.after(500, self._update_frame) 
            return
        frame = cv2.resize(frame, (self.WINDOW_WIDTH, self.WINDOW_HEIGHT), interpolation=INTER_AREA)
        output = self._processar_imagem(frame)
        img_rgb = cv2.cvtColor(output, cv2.COLOR_BGR2RGB)
        img_pil = Image.fromarray(img_rgb)
        img_tk = ImageTk.PhotoImage(image=img_pil)
        self.view.video_label.imgtk = img_tk # pyright: ignore[reportAttributeAccessIssue]
        self.view.video_label.configure(image=img_tk)
        self.window.after(15, self._update_frame)


    def _on_recalibrate_press(self, event=None):
        print(f">>> Botão 'Recalibrar' pressionado. Removendo '{self.CALIBRATION_FILE}'... <<<")
        if os.path.exists(self.CALIBRATION_FILE):
            os.remove(self.CALIBRATION_FILE)
        
        self.sound_manager.stop() # <--- Garante que o som pare
        
        self.exit_status = "recalibrate"
        self.stop_loop = True
        self.window.destroy()

    def _on_quit_press(self, event=None):
        print(">>> Botão 'Sair' pressionado. <<<")
        
        self.sound_manager.stop() # <--- Garante que o som pare
        
        self.exit_status = "quit"
        self.stop_loop = True
        self.window.destroy()

    def start_gui(self):
        print(f">>> Abrindo stream da ESP32: {self.ESP32_STREAM_URL}")
        print(">>> Entrando no loop principal... (Use os botões ou 'q/'r')")
        self.cap = cv2.VideoCapture(self.ESP32_STREAM_URL)
        
        self.sound_manager.start() # <--- INICIA O LOOP DE SOM
        
        self._update_frame()
        self.window.mainloop()
        if self.cap is not None:
            self.cap.release()
        cv2.destroyAllWindows()
        return self.exit_status

    def start(self):
        if not os.path.exists(self.CALIBRATION_FILE):
            self.window.withdraw() 
            calibrator = Calibrator()
            if not calibrator.run():
                print("Falha na calibracao. Encerrando.")
                self.pose.close()
                return "quit"
            print("Dando 2 segundos para o servidor da ESP32 respirar...")
            time.sleep(2) 
            self.window.deiconify() 

        if not self.load_calibration_data():
            print("Nao foi possivel carregar dados de calibracao. Encerrando.")
            self.pose.close()
            return "quit"

        status = self.start_gui()
        
        self.sound_manager.stop() # <--- Garante que o som pare ao final
        
        self.pose.close()
        return status

if __name__ == "__main__":
    while True:
        app = PostureApp()
        status = app.start()
        if status == 'quit':
            break
        elif status == 'recalibrate':
            print(">>> REINICIANDO PARA RECALIBRAR... <<<")
            del app 
            continue
    print(">>> Script encerrado. <<<")