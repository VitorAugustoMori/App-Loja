import sqlite3 # 🛠️ ADICIONADO: Importação do módulo corrigida aqui!
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from database.conexao import conectar_banco 
from ttkbootstrap.dialogs import Messagebox

class janela_adicionar_estoque(tb.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent 
        self.title("Adicionar Item")
        
        largura_tela = self.winfo_screenwidth()
        altura_tela = self.winfo_screenheight()
        largura_adicionar = int(largura_tela * 0.60)
        altura_adicionar = int(altura_tela * 0.35) 
        posicao_x = int((largura_tela / 2) - (largura_adicionar / 2))
        posicao_y = int((altura_tela / 2) - (altura_adicionar / 2))
        self.geometry(f"{largura_adicionar}x{altura_adicionar}+{posicao_x}+{posicao_y}")
        
        self.grab_set()
        self.focus_set()
        self.lift()
        
        self.criar_widgets()

    def salvar_no_banco(self):
        """Pega os dados das Entrys e insere na tabela 'estoque' do SQLite."""
        codigo = self.entry_codigo.get().strip()
        lente = self.entry_lente.get().strip()
        tratamento = self.entry_tratamento.get().strip()
        indice_str = self.entry_indice.get().strip()
        diametro_str = self.entry_diametro.get().strip()
        quantidade_str = self.entry_quantidade.get().strip()

        # Validação simples: Código, Lente e Tratamento são obrigatórios
        if not codigo or not lente or not tratamento:
            Messagebox.show_warning("Por favor, preencha pelo menos os campos Código, Lente e Tratamento.", "Campos Obrigatórios")
            return

        # Conversão segura dos valores numéricos
        try:
            indice = float(indice_str) if indice_str else 0.0
            diametro = int(diametro_str) if diametro_str else 0
            quantidade = int(quantidade_str) if quantidade_str else 0
        except ValueError:
            Messagebox.show_error("Os campos Índice, Diâmetro e Quantidade devem ser numéricos!", "Erro de Digitação")
            return

        try:
            conexao = conectar_banco()
            cursor = conexao.cursor()

            # Executa o comando de inserção no banco
            cursor.execute("""
                INSERT INTO estoque (codigo, lente, tratamento, indice, diametro, quantidade)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (codigo, lente, tratamento, indice, diametro, quantidade))

            conexao.commit()
            conexao.close()

            Messagebox.show_info("Produto adicionado ao estoque com sucesso!", "Sucesso")

            # Avisa a tela de trás (JanelaEstoque) para ler o banco de novo e se atualizar
            if hasattr(self.parent, "atualizar_tabela"):
                self.parent.atualizar_tabela()

            # Fecha este popup de cadastro
            self.destroy()

        except sqlite3.IntegrityError:
            Messagebox.show_error(f"O código '{codigo}' já está cadastrado em outro produto!", "Código Duplicado")
        except Exception as e:
            Messagebox.show_error(f"Erro ao salvar no banco de dados: {e}", "Erro")

    def criar_widgets(self):
        # Codigo
        label_codigo = tb.Label(self, text="Código:", font=("Arial", 9, "bold"))
        label_codigo.place(relx=0.05, rely=0.05)
        self.entry_codigo = tb.Entry(self, font=("Arial", 9), bootstyle="primary")
        self.entry_codigo.place(relx=0.05, rely=0.13, relwidth=0.20, relheight=0.10)

        # LENTE
        label_lente = tb.Label(self, text="Lente:", font=("Arial", 9, "bold"))
        label_lente.place(relx=0.38, rely=0.05)
        self.entry_lente = tb.Entry(self, font=("Arial", 9), bootstyle="primary")
        self.entry_lente.place(relx=0.38, rely=0.13, relwidth=0.20, relheight=0.10)

        # TRATAMENTO
        label_tratamento = tb.Label(self, text="Tratamento:", font=("Arial", 9, "bold"))
        label_tratamento.place(relx=0.71, rely=0.05)
        self.entry_tratamento = tb.Entry(self, font=("Arial", 9), bootstyle="primary")
        self.entry_tratamento.place(relx=0.71, rely=0.13, relwidth=0.20, relheight=0.10)

        # INDICE
        label_indice = tb.Label(self, text="Índice:", font=("Arial", 9, "bold"))
        label_indice.place(relx=0.05, rely=0.33)
        self.entry_indice = tb.Entry(self, font=("Arial", 9), bootstyle="primary")
        self.entry_indice.place(relx=0.05, rely=0.41, relwidth=0.20, relheight=0.10)

        # DIAMETRO
        label_diametro = tb.Label(self, text="Diâmetro:", font=("Arial", 9, "bold"))
        label_diametro.place(relx=0.38, rely=0.33)
        self.entry_diametro = tb.Entry(self, font=("Arial", 9), bootstyle="primary")
        self.entry_diametro.place(relx=0.38, rely=0.41, relwidth=0.20, relheight=0.10)

        # QUANTIDADE
        label_quantidade = tb.Label(self, text="Quantidade:", font=("Arial", 9, "bold"))
        label_quantidade.place(relx=0.71, rely=0.33)
        self.entry_quantidade = tb.Entry(self, font=("Arial", 9), bootstyle="primary")
        self.entry_quantidade.place(relx=0.71, rely=0.41, relwidth=0.20, relheight=0.10)

        # Botão Confirmar
        btn_confirmar = tb.Button(
            self, 
            text="Confirmar Inserção", 
            bootstyle="success", 
            command=self.salvar_no_banco  
        )
        btn_confirmar.place(relx=0.38, rely=0.65, relwidth=0.24, relheight=0.15)

        self.entry_codigo.focus_set()