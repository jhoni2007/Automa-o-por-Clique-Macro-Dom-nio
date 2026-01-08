"""
Script para capturar coordenadas do mouse.
Saída formatada para copiar direto para o config.yaml.
Pressione ESC para sair.
"""

from pynput import mouse, keyboard

def on_click(x, y, button, pressed):
    if pressed:
        # Formato YAML amigável
        print(f"  nome_do_ponto: [{int(x)}, {int(y)}]")

def on_scroll(x, y, dx, dy):
    # Apenas log informativo se precisar medir scroll
    print(f"# SCROLL detectado: {dy} (em {int(x)}, {int(y)})")

def main():
    print("--- MODO DE CAPTURA INICIADO ---")
    print("Clique nos botões do Domínio.")
    print("O terminal mostrará a linha para colar no config.yaml.")
    print("Pressione ESC para sair.")
    print("--------------------------------")

    # Listener de Teclado para o ESC
    listener_k = keyboard.Listener(on_press=lambda k: False if k == keyboard.Key.esc else None)
    listener_k.start()

    # Listener de Mouse
    with mouse.Listener(on_click=on_click, on_scroll=on_scroll) as listener_m:
        listener_k.join() # Espera o ESC ser apertado
        listener_m.stop() # Para o mouse

if __name__ == "__main__":
    main()