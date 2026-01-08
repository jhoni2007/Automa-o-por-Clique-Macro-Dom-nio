# Automação de cliques para DOMINIO THOMSON ROUTERS

Este projeto fornece um esqueleto para automação baseada em cliques usando `pyautogui`, pensado para interagir com o sistema DOMINIO (Thomson routers). Ele usa coordenadas ou reconhecimento de imagem para acionar cliques.

Principais arquivos
- `automation.py`: script principal com helpers e CLI.
- `config.yaml`: configuração de exemplo (coords e sequências).
- `requirements.txt`: dependências.

Instalação

1. Crie um ambiente virtual e ative-o (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Recomendo instalar `opencv-python` para reconhecimento de imagens com confiança.

Como usar

- Listar sequências disponíveis:

```powershell
python automation.py list --config config.yaml
```

- Executar sequência (ex.: `login_router`):

```powershell
python automation.py run login_router --config config.yaml
```

- Tirar screenshot (para capturar imagens a usar com `image` steps):

```powershell
python automation.py screenshot tela.png
```

Boas práticas e segurança
- Sempre teste em uma área segura antes de rodar em produção.
- Use `pyautogui.FAILSAFE = True` (já ativado) — mova o mouse para o canto superior esquerdo para abortar.
- Preferir steps por `image` (capturas) quando a UI muda de posição; usar `coords` quando a posição for estável.
- Ajuste delays (`wait`) entre ações conforme a performance do sistema.

Próximos passos que posso ajudar a fazer
- Mapear as coordenadas reais do seu sistema DOMINIO (posso gerar um pequeno script para capturar coordenadas ao clicar).
- Ajudar a capturar screenshots das telas/elementos e salvar em `images/` para usar reconhecimento por imagem.
- Adaptar a sequência `login_router` para os fluxos reais.
