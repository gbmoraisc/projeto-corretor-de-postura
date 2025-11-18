# sound_manager.py
import winsound  
import threading
import time
from posture_defines import PostureError
import config # <--- IMPORTA O NOVO CONFIG

class SoundManager:
    def __init__(self):
        """
        Inicializa o gerenciador de som, que agora roda em um loop
        contínuo em uma thread separada.
        """
        self.sound_thread = None
        self.is_running = threading.Event() # Controla se a thread deve rodar
        self.current_error = PostureError.NONE # O erro que deve ser tocado
        
        # Pausa entre os beeps
        self.gap_sec = config.SOUND_LOOP_GAP_SEC 

        # --- MAPEAMENTO DE SOM (Frequência Hz, Duração ms) ---
        # (DURAÇÕES AUMENTADAS)
        self.sound_map = {
            PostureError.HEAD_PROJECTED: (1000, 700), # Agudo, 0.7s
            PostureError.SHOULDER_HUNCH: (300, 700),  # Grave, 0.7s
            PostureError.SHOULDER_MISALIGNED: (700, 700), # Médio, 0.7s
            PostureError.HEAD_TILT: (700, 700),          # Médio, 0.7s
        }
        
    def _sound_loop(self):
        """
        O loop principal que roda na thread.
        Ele verifica continuamente se um erro está ativo e toca o som.
        """
        while self.is_running.is_set():
            if self.current_error != PostureError.NONE:
                # Se há um erro, pega os parâmetros do som
                params = self.sound_map.get(self.current_error, (600, 700))
                
                try:
                    # Toca o som (Esta chamada é bloqueante)
                    winsound.Beep(params[0], params[1])
                    
                    # Espera a pausa definida no config
                    time.sleep(self.gap_sec)
                except Exception as e:
                    print(f"Erro no winsound: {e}")
                    # Se o som falhar, dorme para não travar a CPU
                    time.sleep(0.5)
            else:
                # Se não há erro, apenas dorme um pouco
                time.sleep(0.1)

    def update_errors(self, active_errors_set):
        """
        Chamado pelo 'postura.py' a cada frame.
        Atualiza qual som deve ser tocado.
        """
        if active_errors_set:
            # Se houver erros, define o primeiro da lista como o som a tocar
            self.current_error = list(active_errors_set)[0]
        else:
            # Se não houver erros, silencia
            self.current_error = PostureError.NONE

    def start(self):
        """Inicia a thread do loop de som."""
        if self.sound_thread is None:
            print("Iniciando SoundManager...")
            self.is_running.set()
            self.sound_thread = threading.Thread(target=self._sound_loop)
            self.sound_thread.start()

    def stop(self):
        """Para a thread do loop de som."""
        if self.sound_thread:
            print("Parando SoundManager...")
            self.is_running.clear()
            self.sound_thread.join() # Espera a thread terminar
            self.sound_thread = None