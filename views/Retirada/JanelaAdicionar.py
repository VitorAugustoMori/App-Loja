import sqlite3
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from database.conexao import conectar_banco 

class JanelaAdicionar(tb.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent 
        self.title("Retirada - Buscar Item no Estoque")
        
        # Guardará o produto encontrado no SQLite para devolver à tela principal
        self.produto_encontrado = None 
        
        # 📐 LAYOUT EXATO DA SUA JANELA DE ESTOQUE
        largura_tela = self.winfo_screenwidth()
        altura_tela = self.winfo_screenheight()
        largura_adicionar = int(largura_tela * 0.60)
        altura_adicionar = int(altura_tela * 0.40) 
        posicao_x = int((largura_tela / 2) - (largura_adicionar / 2))
        posicao_y = int((altura_tela / 2) - (altura_adicionar / 2))
        self.geometry(f"{largura_adicionar}x{altura_adicionar}+{posicao_x}+{posicao_y}")
        
        self.grab_set()
        self.focus_set()
        self.lift()
        
        self.criar_widgets()

    def mostrar_feedback(self, texto, estilo="danger"):
        """Exibe uma mensagem colorida para o usuário na própria janela."""
        self.label_feedback.config(text=texto, bootstyle=estilo)

    def buscar_produto_no_banco(self, event=None):
        """Busca o código digitado diretamente no banco SQLite."""
        codigo_busca = self.entry_codigo.get().strip()
        
        if not codigo_busca:
            return

        try:
            conexao = conectar_banco()
            conexao.row_factory = sqlite3.Row  # Retorna os dados mapeados por nome de coluna
            cursor = conexao.cursor()

            cursor.execute("SELECT * FROM estoque WHERE codigo = ?", (codigo_busca,))
            resultado = cursor.fetchone()
            conexao.close()

            if resultado:
                self.produto_encontrado = dict(resultado)
                self.mostrar_feedback("", "success") # Limpa erros anteriores
                self.preencher_campos_bloqueados()
            else:
                self.produto_encontrado = None
                self.limpar_campos_dados()
                self.mostrar_feedback("Erro: Item não encontrado! Verifique o código.", "danger")
                self.entry_codigo.focus_set()
                self.entry_codigo.selection_range(0, END)

        except Exception as e:
            self.mostrar_feedback(f"Erro ao acessar banco de dados: {e}", "danger")

    def preencher_campos_bloqueados(self):
        """Desbloqueia temporariamente as caixas cinzas, insere os dados técnicos e bloqueia novamente."""
        def forçar_inserção(campo, valor):
            campo.config(state="normal")
            campo.delete(0, END)
            campo.insert(0, str(valor))
            campo.config(state="disabled")

        forçar_inserção(self.entry_lente, self.produto_encontrado.get("lente", ""))
        forçar_inserção(self.entry_tratamento, self.produto_encontrado.get("tratamento", ""))
        forçar_inserção(self.entry_indice, self.produto_encontrado.get("indice", "0.0"))
        forçar_inserção(self.entry_diametro, self.produto_encontrado.get("diametro", "0"))

        # Libera a quantidade para o operador digitar e foca nela
        self.entry_quantidade.delete(0, END)
        self.entry_quantidade.insert(0, "1")  # Sugere 1 por padrão
        self.entry_quantidade.focus_set()
        self.entry_quantidade.selection_range(0, END)

    def limpar_campos_dados(self):
        """Limpa as caixas de texto se a busca falhar."""
        campos = [self.entry_lente, self.entry_tratamento, self.entry_indice, self.entry_diametro]
        for campo in campos:
            campo.config(state="normal")
            campo.delete(0, END)
            campo.config(state="disabled")
        self.entry_quantidade.delete(0, END)

    def enviar_para_o_carrinho(self):
        """Valida a quantidade e joga o produto para o 'carrinho' da JanelaRetirada."""
        if not self.produto_encontrado:
            self.mostrar_feedback("Erro: Nenhum produto válido foi localizado pelo código!", "danger")
            return

        quantidade_str = self.entry_quantidade.get().strip()
        try:
            quantidade = int(quantidade_str)
            if quantidade <= 0:
                raise ValueError
        except ValueError:
            self.mostrar_feedback("Erro: A quantidade informada deve ser um número inteiro maior que zero!", "danger")
            self.entry_quantidade.focus_set()
            return

        # Validação de segurança de estoque do laboratório
        estoque_atual = self.produto_encontrado.get("quantidade", 0)
        if quantidade > estoque_atual:
            self.mostrar_feedback(f"Erro: Quantidade indisponível! Estoque atual em sistema: {estoque_atual} un.", "danger")
            self.entry_quantidade.focus_set()
            return

        # Envia o pacote de dados de volta para a tabela da JanelaRetirada
        if hasattr(self.parent, "adicionar_produto_ao_carrinho"):
            self.parent.adicionar_produto_ao_carrinho(self.produto_encontrado, quantidade)

        self.destroy()

    def criar_widgets(self):
        # ------------------- LINHA 1 (Y = 0.05 / 0.13) -------------------
        # CÓDIGO (Livre para digitar/bipar e dar Enter)
        label_codigo = tb.Label(self, text="Código:", font=("Arial", 9, "bold"))
        label_codigo.place(relx=0.05, rely=0.05)
        self.entry_codigo = tb.Entry(self, font=("Arial", 9), bootstyle="primary")
        self.entry_codigo.place(relx=0.05, rely=0.13, relwidth=0.20, relheight=0.10)

        # LENTE (Cinza / Desativado)
        label_lente = tb.Label(self, text="Lente:", font=("Arial", 9, "bold"))
        label_lente.place(relx=0.38, rely=0.05)
        self.entry_lente = tb.Entry(self, font=("Arial", 9), state="disabled")
        self.entry_lente.place(relx=0.38, rely=0.13, relwidth=0.20, relheight=0.10)

        # TRATAMENTO (Cinza / Desativado)
        label_tratamento = tb.Label(self, text="Tratamento:", font=("Arial", 9, "bold"))
        label_tratamento.place(relx=0.71, rely=0.05)
        self.entry_tratamento = tb.Entry(self, font=("Arial", 9), state="disabled")
        self.entry_tratamento.place(relx=0.71, rely=0.13, relwidth=0.20, relheight=0.10)

        # ------------------- LINHA 2 (Y = 0.33 / 0.41) -------------------
        # INDICE (Cinza / Desativado)
        label_indice = tb.Label(self, text="Índice:", font=("Arial", 9, "bold"))
        label_indice.place(relx=0.05, rely=0.33)
        self.entry_indice = tb.Entry(self, font=("Arial", 9), state="disabled")
        self.entry_indice.place(relx=0.05, rely=0.41, relwidth=0.20, relheight=0.10)

        # DIAMETRO (Cinza / Desativado)
        label_diametro = tb.Label(self, text="Diâmetro:", font=("Arial", 9, "bold"))
        label_diametro.place(relx=0.38, rely=0.33)
        self.entry_diametro = tb.Entry(self, font=("Arial", 9), state="disabled")
        self.entry_diametro.place(relx=0.38, rely=0.41, relwidth=0.20, relheight=0.10)

        # QUANTIDADE (Livre para digitação da Saída)
        label_quantidade = tb.Label(self, text="Quantidade:", font=("Arial", 9, "bold"))
        label_quantidade.place(relx=0.71, rely=0.33)
        self.entry_quantidade = tb.Entry(self, font=("Arial", 9), bootstyle="primary")
        self.entry_quantidade.place(relx=0.71, rely=0.41, relwidth=0.20, relheight=0.10)

        # 📢 LABEL DE FEEDBACK (Mensagens de Erro/Aviso)
        self.label_feedback = tb.Label(self, text="", font=("Arial", 10, "bold"), anchor="center")
        self.label_feedback.place(relx=0.05, rely=0.58, relwidth=0.90)

        # BOTÃO CONFIRMAR RETIRADA
        btn_confirmar = tb.Button(
            self, 
            text="Confirmar Retirada", 
            bootstyle="success", 
            command=self.enviar_para_o_carrinho  
        )
        btn_confirmar.place(relx=0.38, rely=0.72, relwidth=0.24, relheight=0.15)

        # GATILHOS DE TECLADO (BINDS)
        self.entry_codigo.bind("<Return>", self.buscar_produto_no_banco)
        self.entry_quantidade.bind("<Return>", lambda e: self.enviar_para_o_carrinho())

        # Cursor começa piscando no Código
        self.entry_codigo.focus_set()