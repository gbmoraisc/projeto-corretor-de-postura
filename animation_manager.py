# animation_manager.py
import cv2
import os
import numpy as np
from posture_defines import Gesture 

class AnimationManager:
    def __init__(self):
        # --- TAMANHO ATUALIZADO ---
        self.MEME_SIZE = (200, 200) # Menor, como um "detalhe"
        self.memes = self._carregar_memes()
        
        self.gesture_map = {
            Gesture.CINEMA: "cinema",
            Gesture.THINK_ABOUT_IT: "thinkaboutit",
            Gesture.NAO_GRITA: "naogrita"
        }

    def _overlay_image_simple(self, main_frame, overlay_img, x_offset, y_offset):
        """
        Lógica de overlay (sobreposição) que lida com AMBOS os casos:
        1. PNGs com 4 canais (Transparência/Alfa)
        2. JPGs/PNGs com 3 canais (usa máscara de cor preta)
        """
        try:
            h, w = overlay_img.shape[:2]
            y1, y2 = y_offset, y_offset + h
            x1, x2 = x_offset, x_offset + w

            if y2 > main_frame.shape[0] or x2 > main_frame.shape[1] or y1 < 0 or x1 < 0: 
                return main_frame

            # Região de Interesse no frame principal
            roi = main_frame[y1:y2, x1:x2]

            # --- LÓGICA DE SOBREPOSIÇÃO ATUALIZADA ---
            if overlay_img.shape[2] == 4:
                # --- CASO 1: PNG COM CANAL ALFA (ex: ThinkAboutIt) ---
                overlay_rgb = overlay_img[:, :, :3]
                alpha_mask = overlay_img[:, :, 3] / 255.0
                alpha_inv = 1.0 - alpha_mask

                img_bg = (roi * np.expand_dims(alpha_inv, axis=2)).astype(np.uint8)
                img_fg = (overlay_rgb * np.expand_dims(alpha_mask, axis=2)).astype(np.uint8)

                final_roi = cv2.add(img_bg, img_fg)
            
            else:
                # --- CASO 2: JPG ou PNG sem Alfa (ex: Cinema, NaoGrita) ---
                # Usa a máscara de cor preta como fallback
                lower_bound = np.array([1, 1, 1], dtype=np.uint8)
                upper_bound = np.array([255, 255, 255], dtype=np.uint8)
                mask = cv2.inRange(overlay_img, lower_bound, upper_bound)
                
                mask_inv = cv2.bitwise_not(mask)
                bg_roi = cv2.bitwise_and(roi, roi, mask = mask_inv)
                fg_overlay = cv2.bitwise_and(overlay_img, overlay_img, mask = mask)
                final_roi = cv2.add(bg_roi, fg_overlay)
            
            main_frame[y1:y2, x1:x2] = final_roi
            # -----------------------------------------------
            
            return main_frame
        
        except Exception as e:
            print(f"!!! ERRO ao aplicar overlay: {e}")
            return main_frame

    def _carregar_memes(self):
        memes = {}
        pasta_imagens = "imagens" 
        nomes_memes = {
            "cinema": "AbsoluteCinema.png",     # Este é JPG/3-Canais
            "thinkaboutit": "ThinkAboutIt.png", # Este é PNG/4-Canais
            "naogrita": "NaoGrita.png"          # Este é JPG/3-Canais
        }
        for nome_logico, nome_arquivo in nomes_memes.items():
            try:
                caminho_completo = os.path.join(pasta_imagens, nome_arquivo)
                
                # --- CORREÇÃO: Lê 4 canais SE ELES EXISTIREM ---
                meme_image = cv2.imread(caminho_completo, cv2.IMREAD_UNCHANGED)
                # ----------------------------------------------

                if meme_image is None:
                    raise FileNotFoundError(f"Arquivo '{caminho_completo}' nao encontrado.")
                
                # Redimensiona mantendo a proporção (se necessário) e adiciona padding
                resized_image = cv2.resize(meme_image, self.MEME_SIZE, interpolation=cv2.INTER_AREA)
                
                # Garante que a imagem tenha o mesmo número de canais após o resize
                # (O resize pode descartar o alfa, então precisamos re-checar)
                if meme_image.shape[2] == 4 and resized_image.shape[2] == 3:
                     # Se o alfa foi perdido, recarrega e redimensiona de novo 
                     # (isso é um bug comum do OpenCV, mas vamos garantir)
                     print(f"Aviso: Alfa perdido no resize de {nome_logico}. Recarregando.")
                     meme_image_rgba = cv2.imread(caminho_completo, cv2.IMREAD_UNCHANGED)
                     resized_image = cv2.resize(meme_image_rgba, self.MEME_SIZE, interpolation=cv2.INTER_AREA)

                memes[nome_logico] = resized_image
                
                canais = resized_image.shape[2] if len(resized_image.shape) > 2 else 1
                print(f"Meme '{nome_logico}' ({nome_arquivo}) carregado (Canais: {canais}).")

            except Exception as e:
                print(f"!!! ATENCAO ({nome_logico}): {e}")
        return memes
        
    def draw_animation(self, gesture_code, image_out, h, w):
        meme_key = self.gesture_map.get(gesture_code)

        if meme_key and meme_key in self.memes:
            meme_img = self.memes[meme_key]
            
            margin = 30 
            x_offset = w - meme_img.shape[1] - margin
            y_offset = margin
            
            image_out = self._overlay_image_simple(image_out, meme_img, x_offset, y_offset)
            
        return image_out