# 🤖 Verificador de Postura com IA e ESP32-CAM

![Status](https://img.shields.io/badge/Status-Concluído-brightgreen)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Licença](https://img.shields.io/badge/Licença-MIT-yellow)

Este projeto é um assistente de IA em tempo real projetado para monitorar a postura do usuário (com foco na cabeça e ombros) enquanto ele trabalha no computador. Ele utiliza uma **ESP32-CAM** como uma webcam Wi-Fi dedicada, processando o vídeo em um PC para fornecer alertas sonoros e visuais sobre má postura, além de exibir animações baseadas em gestos.

---

## 🎯 Objetivo Principal

O objetivo é combater os problemas de saúde (dores nas costas, pescoço e ombros) causados por longas horas de trabalho em má postura. A aplicação monitora ativamente o usuário e fornece feedback instantâneo (visual e sonoro) no momento em que a postura se desvia do ideal, incentivando a correção imediata.

---

## ✨ Funcionalidades

* **Detecção de Postura em Tempo Real:** Utiliza MediaPipe para analisar o vídeo e detectar os seguintes erros de postura:
    * **Postura Corcunda** (Ombros curvados para frente)
    * **Cabeça Projetada** (Pescoço de "tartaruga")
    * **Ombros Desalinhados** (Inclinação lateral)
    * **Cabeça Torta** (Inclinação lateral)
* **👋 Reconhecimento de Gestos:** Detecta gestos específicos do usuário (Cinema, Pensando, Não Grita) e exibe animações ("memes") correspondentes na tela.
* **🔊 Alertas Sonoros Inteligentes:** Utiliza um gerenciador de som (`SoundManager`) que:
    * Toca um som de alerta *diferente* para cada tipo de erro de postura.
    * O som **repete** enquanto a postura estiver errada.
    * O som **para automaticamente** quando a postura é corrigida.
* **🚀 Calibração Automática Personalizada:** Na primeira execução, o script executa um ciclo de calibração de 5 segundos. Ele calcula a **média** da sua postura ideal e a salva em `calibracao.json`, garantindo que os alertas sejam personalizados para o *seu* corpo e eliminando falsos positivos.
* **🔌 Arquitetura Híbrida Eficiente:** Usa a ESP32-CAM apenas como um "Olho" (streaming de vídeo), enquanto o PC atua como o "Cérebro" (processamento de IA). Isso torna o sistema leve e rápido.
* **🖥️ Interface Gráfica Simples:** Uma janela Tkinter exibe o feed de vídeo, os alertas e os botões de "Recalibrar" e "Sair".

---

## 🏗️ Arquitetura do Sistema

O projeto funciona em um modelo "Olho-Cérebro" de processamento remoto:

1.  **👁️ O "Olho" (ESP32-CAM):** Roda o firmware `CameraWebServer.ino`. Sua única tarefa é capturar o vídeo em baixa resolução (QVGA) e alta compressão (JPEG) e transmiti-lo continuamente pela rede Wi-Fi.
2.  **🧠 O "Cérebro" (PC - Python):** O script `postura.py` recebe o stream de vídeo da ESP32. Ele usa a IA (MediaPipe) para analisar os frames, e então delega as decisões para "minitélebres" (os *analyzers* e *managers*), que retornam "sinais" (códigos de erro/gesto) para o script principal tomar as ações.

---

## 🛠️ Tecnologias Utilizadas

| Categoria | Tecnologia | Propósito |
| :--- | :--- | :--- |
| **Hardware** | ESP32-CAM | O "Olho" do sistema; captura e transmite o vídeo. |
| **Firmware** | C++ (Arduino) | Roda o `CameraWebServer.ino` na ESP32. |
| **Linguagem (Cérebro)** | **Python 3.10+** | Linguagem principal da aplicação. |
| **Inteligência Artificial** | **MediaPipe** | Detecção de landmarks (pontos-chave) do corpo. |
| **Visão Computacional**| **OpenCV** | Captura e processamento do stream de vídeo MJPEG. |
| **Interface Gráfica** | **Tkinter** | Exibição da janela, vídeo e botões. |
| **Processamento** | **NumPy** | Cálculos de distância e métricas da postura. |
| **Áudio** | **winsound** | Toca os "beeps" de alerta no Windows. |
| **Imagens** | **Pillow (PIL)** | Converte frames do OpenCV para o formato do Tkinter. |

---

## 🚀 Instalação e Execução

Siga este passo a passo para configurar e rodar o projeto.

### Passo 1: Adquirir o Hardware (O "Olho")

Você precisará da câmera ESP32 e, crucialmente, de um "shield" (placa adaptadora) para facilitar a programação e a alimentação.

* **O que comprar:** Procure pelo kit **"ESP32-CAM + Shield ESP32-CAM-MB"**.
* **Por que o Shield?** A placa ESP32-CAM pura não tem uma porta USB. O shield `ESP32-CAM-MB` adiciona uma porta **Micro USB** e os botões necessários, permitindo que você a conecte diretamente ao seu PC com um cabo Micro USB comum para carregar o firmware.
* **Onde Comprar (Sugestões de Lojas):**
    * Mercado Livre
    * Shopee
    * MakerHero
    * Usinainfo
    * Bit Maker
    * Outras lojas de eletrônica e robótica.

### Passo 2: Configurar o "Cérebro" (PC)

1.  **Clonar o Repositório:** Faça o download (ou clone) de todos os arquivos deste projeto para uma pasta no seu computador (ex: `C:\Código_IOT`).
2.  **Instalar Bibliotecas Python:** Abra seu terminal (PowerShell ou CMD) e instale todas as dependências necessárias. Crie um arquivo `requirements.txt` com o conteúdo abaixo e execute `pip install -r requirements.txt`.

    **`requirements.txt`:**
    ```
    opencv-python
    mediapipe
    numpy
    Pillow
    ```
3.  **Instalar o Software da ESP32:** Baixe e instale a **Arduino IDE** (versão 1.8.x ou 2.x) a partir do site oficial.

### Passo 3: Carregar o Firmware (Programar o "Olho")

1.  **Conectar a Placa:** Conecte sua ESP32-CAM (já encaixada no shield MB) ao seu PC usando um **cabo Micro USB**.
2.  **Instalar o Gerenciador de Placas ESP32 (Se for a 1ª vez):**
    * Abra a Arduino IDE, vá em `Arquivo` > `Preferências`.
    * Em "URLs Adicionais de Gerenciadores de Placas", cole o seguinte link:
        ```
        [https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json](https://raw.githubusercontent.com/espressif/arduino-esp32/gh-pages/package_esp32_index.json)
        ```
    * Clique em "OK".
    * Vá em `Ferramentas` (Tools) > `Placa` (Board) > `Gerenciador de Placas` (Board Manager).
    * Procure por "**esp32**".
    * Encontre "esp32 by Espressif Systems" e instale a **versão 2.0.5** (versões mais novas podem ter problemas de compatibilidade com a câmera).
3.  **Abrir o Código Correto:**
    * Vá em `Arquivo` > `Exemplos` > `ESP32` > `Camera` e clique em **`CameraWebServer`**.
    * Uma nova janela com várias abas (ex: `app_httpd.cpp`) será aberta.
4.  **Colar o Firmware Otimizado:**
    * Na aba principal (`CameraWebServer.ino`), apague todo o código e **substitua-o** pelo conteúdo do arquivo `CameraWebServer.ino` deste projeto (a versão v2.7+, otimizada para QVGA, brilho e estabilidade).
5.  **Configurar sua Rede (Obrigatório):**
    * Dentro do código que você acabou de colar, edite estas linhas com o nome e a senha exatos do seu Wi-Fi local:
    ```cpp
    // ===========================
    // Credenciais de Wi-Fi
    // ===========================
    const char* ssid = "SEU_NOME_WIFI_AQUI";
    const char* password = "SUA_SENHA_WIFI_AQUI";
    ```
6.  **Selecionar a Placa e Porta:**
    * Vá em `Ferramentas` > `Placa` > `ESP32 Arduino`.
    * Selecione **"AI Thinker ESP32-CAM"**.
    * Vá em `Ferramentas` > `Porta` e selecione a porta COM à qual sua placa está conectada (ex: `COM4`).
7.  **Fazer o Upload:**
    * Clique no botão "Carregar" (a seta para a direita) na Arduino IDE.

### Passo 4: Executar a Aplicação

1.  Com a ESP32-CAM ligada, abra o **Monitor Serial** na Arduino IDE (Baud 115200) e pressione o botão "Reset" na placa.
2.  Anote o IP que aparecer. (ex: `O Stream (para o Python) esta em: http://192.168.0.134:81/stream`).
3.  Abra o arquivo `config.py` no seu PC (no `C:\Código_IOT`).
4.  Atualize a variável `ESP32_STREAM_URL` com o IP que você acabou de anotar.
    ```python
    # config.py
    ESP32_STREAM_URL = "[http://192.168.0.134:81/stream](http://192.168.0.134:81/stream)"
    ```
5.  Finalmente, execute o programa principal no seu terminal:
    ```bash
    python postura.py
    ```
6.  **Calibração:** Na primeira vez, a janela de calibração será aberta. Sente-se reto, com boa iluminação frontal, e mantenha a pose por 5 segundos.
7.  **Uso:** O programa principal será iniciado e começará a monitorar sua postura e gestos em tempo real.

---

## 📂 Estrutura dos ArquivosProjeto-IA-Postura/

```cls
Projeto-IA-Postura/
├── imagens/
│   ├── AbsoluteCinema.png
│   ├── ThinkAboutIt.png
│   └── NaoGrita.png
├── calibracao.py             (Lógica de calibração automática por média)
├── posture_analyzer.py       (Juiz de Postura - retorna "sinais")
├── gesture_analyzer.py       (Juiz de Gestos - retorna "sinais")
├── animation_manager.py      (Desenha os memes na tela)
├── sound_manager.py          (Toca os alertas sonoros contínuos)
├── posture_defines.py        (Dicionário de "Sinais" - PostureError, Gesture)
├── config.py                 (Configurações centrais - IP, Timers)
├── gui.py                    (A janela da aplicação - Tkinter)
├── postura.py                (O Cérebro Central / Controlador)
├── test_sound.py             (Script para testar os sons)
├── requirements.txt          (Dependências do Python)
└── README.md                 (Este arquivo)
```
