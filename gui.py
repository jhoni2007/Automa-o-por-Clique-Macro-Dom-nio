import tkinter as tk
from tkinter import ttk, messagebox
import automation  # Importa o script principal
import threading   # Para não travar a tela
import time

class TesterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Painel de Automação - Domínio")
        self.root.geometry("450x600")
        
        # Carrega Config inicial
        self.reload_config_data()

        # --- Seção 1: Testes Unitários ---
        lbl_frame = tk.LabelFrame(root, text="Teste Unitário (Ação Única)", padx=10, pady=10)
        lbl_frame.pack(fill="x", padx=10, pady=10)

        # Combo Coordenadas
        tk.Label(lbl_frame, text="Coordenada (coords):").pack(anchor="w")
        self.combo_coords = ttk.Combobox(lbl_frame, values=self.coords_keys)
        self.combo_coords.pack(fill="x", pady=2)
        tk.Button(lbl_frame, text="Testar Clique", command=self.run_click_thread, bg="#4CAF50", fg="white").pack(fill="x", pady=5)

        # Digitação
        tk.Label(lbl_frame, text="Texto para digitar:").pack(anchor="w")
        self.entry_text = tk.Entry(lbl_frame)
        self.entry_text.pack(fill="x", pady=2)
        tk.Button(lbl_frame, text="Testar Digitação", command=self.run_type_thread, bg="#2196F3", fg="white").pack(fill="x", pady=5)

        # Scroll
        tk.Label(lbl_frame, text="Scroll (Negativo=Baixo / Positivo=Cima):").pack(anchor="w")
        self.entry_scroll = tk.Entry(lbl_frame)
        self.entry_scroll.insert(0, "-300")
        self.entry_scroll.pack(fill="x", pady=2)
        tk.Button(lbl_frame, text="Testar Scroll", command=self.run_scroll_thread, bg="#FF9800", fg="white").pack(fill="x", pady=5)

        # --- Seção 2: Sequências Completas ---
        seq_frame = tk.LabelFrame(root, text="Executor de Sequências (Fluxo Completo)", padx=10, pady=10, fg="blue")
        seq_frame.pack(fill="x", padx=10, pady=10)

        tk.Label(seq_frame, text="Selecione a Sequência:").pack(anchor="w")
        self.combo_sequences = ttk.Combobox(seq_frame, values=self.sequences_keys)
        self.combo_sequences.pack(fill="x", pady=5)

        btn_run_seq = tk.Button(seq_frame, text="▶ EXECUTAR SEQUÊNCIA", command=self.run_sequence_thread, bg="#E91E63", fg="white", font=("Arial", 10, "bold"))
        btn_run_seq.pack(fill="x", pady=10)
        
        # Botão de Recarregar Config (Rodapé)
        tk.Button(root, text="🔄 Recarregar YAML", command=self.reload_ui_config).pack(pady=10)

    def reload_config_data(self):
        self.config = automation.load_config()
        self.coords_keys = sorted(list(self.config.get("coords", {}).keys()))
        self.sequences_keys = sorted(list(self.config.get("sequences", {}).keys()))

    def reload_ui_config(self):
        self.reload_config_data()
        self.combo_coords['values'] = self.coords_keys
        self.combo_sequences['values'] = self.sequences_keys
        messagebox.showinfo("Atualizado", "Configurações recarregadas do YAML!")

    # --- Executores em Thread (Para não travar a GUI) ---

    def run_click_thread(self):
        name = self.combo_coords.get()
        if not name: return
        threading.Thread(target=lambda: automation.click_named_coord(self.config, name)).start()

    def run_type_thread(self):
        text = self.entry_text.get()
        threading.Thread(target=lambda: automation.type_text(text)).start()

    def run_scroll_thread(self):
        try:
            val = int(self.entry_scroll.get())
            threading.Thread(target=lambda: automation.scroll_screen(val)).start()
        except ValueError:
            pass

    def run_sequence_thread(self):
        seq_name = self.combo_sequences.get()
        if not seq_name:
            messagebox.showwarning("Aviso", "Selecione uma sequência na lista.")
            return
        
        # Minimiza a interface para ela não ficar na frente do site
        self.root.iconify()
        
        def task():
            time.sleep(1) # Tempo para a janela sumir
            automation.run_sequence(seq_name, self.config)
            
            # Quando acabar, restaura a janela
            self.root.deiconify()
            messagebox.showinfo("Concluído", f"Sequência '{seq_name}' finalizada.")
            
        threading.Thread(target=task).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = TesterApp(root)
    root.mainloop()