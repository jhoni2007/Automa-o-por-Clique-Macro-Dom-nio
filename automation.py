import argparse
import logging
import os
import sys
import time
from typing import Any, Dict

import pyautogui
import yaml
import pygetwindow as gw 

# Configurações globais
pyautogui.FAILSAFE = True
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s: %(message)s")
LOG = logging.getLogger("automation")

# --- Funções Auxiliares (Ações Básicas) ---

def load_config(path: str = "config.yaml") -> Dict[str, Any]:
    if not os.path.exists(path):
        LOG.error("Config file not found: %s", path)
        return {}
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}

def click_coords(x: int, y: int, delay: float = 0.2, clicks: int = 1, interval: float = 0.0):
    LOG.info("Movendo para %s,%s e clicando", x, y)
    pyautogui.moveTo(x, y, duration=0.2)
    pyautogui.click(x, y, clicks=clicks, interval=interval)
    time.sleep(delay)

def click_named_coord(config: Dict[str, Any], name: str):
    coords = config.get("coords", {}).get(name)
    if not coords:
        LOG.error("Coord '%s' not found in config", name)
        return False
    click_coords(coords[0], coords[1])
    return True

def type_text(text: str, interval: float = 0.1):
    LOG.info("Digitando texto: %s", text)
    pyautogui.write(str(text), interval=interval)

def scroll_screen(amount: int):
    LOG.info("Realizando scroll: %s", amount)
    try:
        pyautogui.scroll(int(amount))
    except Exception as e:
        LOG.error(f"Erro no scroll: {e}")

def focus_window(window_title: str):
    try:
        windows = gw.getWindowsWithTitle(window_title)
        if windows:
            windows[0].activate()
            LOG.info("Janela '%s' focada.", window_title)
        else:
            LOG.warning("Janela '%s' não encontrada.", window_title)
    except Exception as e:
        LOG.error("Erro ao focar janela: %s", e)

def click_image(path: str, timeout: float = 10.0, confidence: float = 0.8) -> bool:
    LOG.info("Procurando imagem: %s", path)
    start = time.time()
    while time.time() - start < timeout:
        try:
            loc = pyautogui.locateCenterOnScreen(path, confidence=confidence)
        except Exception as e:
            LOG.debug("Imagem locate error: %s", e)
            loc = None
        
        if loc:
            click_coords(loc.x, loc.y)
            return True
        time.sleep(0.5)
    
    LOG.warning("Imagem não encontrada dentro do timeout: %s", path)
    return False

# --- Lógica de Execução de Passos ---

def perform_step(step: Dict[str, Any], config: Dict[str, Any]):
    t = step.get("type") or step.get("action") 

    if t == "coords" or t == "click":
        name = step.get("name") or step.get("target")
        if name:
            return click_named_coord(config, name)
        else:
            x, y = step.get("x"), step.get("y")
            if x is not None and y is not None:
                click_coords(int(x), int(y))
                return True
            LOG.error("Passo de clique sem alvo definido")
            return False

    if t == "image":
        path = step.get("path")
        if not path:
            return False
        return click_image(path, timeout=step.get("timeout", 10), confidence=step.get("confidence", 0.8))

    if t == "text" or t == "type":
        text = step.get("value") or step.get("text", "")
        competencia = config.get("selected_competencia")
        if competencia:
            text = str(text).replace("{competencia}", str(competencia))
        type_text(text, step.get("interval", 0.05))
        return True

    if t == "scroll":
        amount = int(step.get("amount", 0))
        x, y = step.get("x"), step.get("y")
        if x is not None and y is not None:
            pyautogui.moveTo(int(x), int(y), duration=0.1)
        scroll_screen(amount)
        time.sleep(step.get("delay", 0.5))
        return True

    if t == "wait":
        secs = float(step.get("seconds", 1))
        LOG.info("Aguardando %s segundos", secs)
        time.sleep(secs)
        return True

    LOG.error("Tipo de step desconhecido: %s", t)
    return False

# --- A FUNÇÃO QUE ESTAVA FALTANDO ---
def run_sequence(name: str, config: Dict[str, Any]):
    sequences = config.get("sequences", {})
    seq_data = sequences.get(name)
    
    if not seq_data:
        LOG.error("Sequência '%s' não encontrada", name)
        return False

    if isinstance(seq_data, list):
        steps = seq_data
    else:
        steps = seq_data.get("steps", [])

    LOG.info(">>> Iniciando sequência: %s", name)
    
    for i, step in enumerate(steps, start=1):
        LOG.info("--- Step %d: %s ---", i, step.get("type") or step.get("action"))
        try:
            ok = perform_step(step, config)
        except pyautogui.FailSafeException:
            LOG.critical("FailSafe ativado! Abortando.")
            return False
        
        if not ok and step.get("required", True):
            LOG.error("Step %d falhou e é obrigatório. Parando sequência.", i)
            return False
        time.sleep(0.5)

    LOG.info("<<< Sequência finalizada: %s", name)
    return True

def capture_screenshot(path: str):
    im = pyautogui.screenshot()
    im.save(path)
    LOG.info("Screenshot salva em %s", path)

def main():
    parser = argparse.ArgumentParser(description="Automação Domínio")
    parser.add_argument("command", choices=["run", "list", "screenshot"], help="Comando")
    parser.add_argument("name", nargs="?", help="Nome da sequência ou arquivo")
    parser.add_argument("--config", default="config.yaml", help="Arquivo config")
    args = parser.parse_args()

    cfg = load_config(args.config)

    if args.command == "list":
        print("Sequências disponíveis:")
        for k in cfg.get("sequences", {}).keys():
            print(f" - {k}")
        return

    if args.command == "screenshot":
        target = args.name or "screenshot.png"
        capture_screenshot(target)
        return

    if args.command == "run":
        if not args.name:
            LOG.error("Especifique o nome da sequência.")
            sys.exit(1)
        ok = run_sequence(args.name, cfg)
        if not ok:
            sys.exit(2)

if __name__ == "__main__":
    main()