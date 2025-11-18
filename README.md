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

1.  Conecte sua ESP32-CAM (já encaixada no shield MB) ao seu PC usando o **cabo Micro USB**.
2.  Abra a **Arduino IDE**.
3.  Vá em `Arquivo` > `Exemplos` > `ESP32` > `Camera` e clique em **`CameraWebServer`**.
4.  Uma nova janela com várias abas (ex: `app_httpd.cpp`) será aberta.
5.  Na aba principal (`CameraWebServer.ino`), substitua **todo** o código pelo conteúdo do arquivo `CameraWebServer.ino` deste projeto (a versão v2.7+, otimizada para QVGA, brilho e estabilidade).
6.  Verifique se suas credenciais de Wi-Fi (`ssid` e `password`) estão corretas no topo do arquivo `.ino`.
7.  Selecione a placa correta na IDE (ex: "AI Thinker ESP32-CAM") e a porta COM correta.
8.  Faça o **Upload** do código para sua ESP32-CAM.

### Passo 4: Executar a Aplicação

1.  Com a ESP32-CAM ligada (conectada via USB ou a uma fonte 5V), abra o **Monitor Serial** na Arduino IDE (Baud 115200) e pressione o botão "Reset" na placa.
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
