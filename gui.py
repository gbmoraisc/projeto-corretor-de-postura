import tkinter as tk
from tkinter import ttk

class AppView(ttk.Frame):
    """
    Esta classe representa a 'Tela' (View) da nossa aplicação.
    Ela herda de um Frame do Tkinter e constrói todos os widgets visuais.
    """
    def __init__(self, parent_window):
        """
        Constrói a interface gráfica (GUI) dentro da janela 'parent'.
        """
        super().__init__(parent_window)
        
        # Faz o frame principal expandir para preencher a janela
        self.pack(fill=tk.BOTH, expand=True)
        
        # --- 1. Label de Vídeo ---
        # É aqui que o vídeo da câmera será exibido
        self.video_label = ttk.Label(self)
        self.video_label.pack(pady=10, padx=10)
        
        # --- 2. Frame de Botões ---
        # Um container para organizar os botões
        button_frame = ttk.Frame(self)
        button_frame.pack(pady=10)
        
        # --- 3. Botões ---
        # Os botões são criados aqui, mas serão 'ligados' pelo postura.py
        self.recal_button = ttk.Button(button_frame, text="Recalibrar (R)")
        self.recal_button.pack(side=tk.LEFT, padx=5)
        
        self.quit_button = ttk.Button(button_frame, text="Sair (Q)")
        self.quit_button.pack(side=tk.LEFT, padx=5)