import ttkbootstrap as tb
from ttkbootstrap.constants import *
from .janela_adicionar_estoque import janela_adicionar_estoque
from views.estoque.janela_editar_produto import JanelaEditarEstoque
from database.conexao import buscar_todos_produtos 
from ttkbootstrap.dialogs import Messagebox # 🛠️ IMPORTADO: Necessário para os alertas de aviso

class JanelaEstoque(tb.Frame): 
    def __init__(self, parent):  
        super().__init__(parent, bootstyle="white")

        self.criar_widgets()
        self.atualizar_tabela()

    def carregar_dados_do_banco(self):
        try:
            return buscar_todos_produtos()
        except Exception as e:
            print(f"Erro ao buscar dados do SQLite: {e}")
            return []

    def atualizar_tabela(self):
        """Limpa a Treeview e relê todos os dados atualizados do banco SQLite."""
        # 1. Limpa o que estava na tabela antes
        for item in self.tabela.get_children():
            self.tabela.delete(item)
            
        # 2. Puxa os dados fresquinhos do banco
        dados_banco = self.carregar_dados_do_banco()
        
        # 3. Insere linha por linha passando TODOS os atributos do banco
        for item in dados_banco:
            id_banco = item.get("id")
            codigo = item.get("codigo")
            lente = item.get("lente")
            tratamento = item.get("tratamento")
            indice = item.get("indice", 0.0)
            diametro = item.get("diametro", 0)
            qtd = item.get("quantidade", 0)
            
            # Passando os valores na ordem exata definida em 'colunas'
            self.tabela.insert("", END, values=(id_banco, codigo, lente, tratamento, indice, diametro, qtd))

    def abrir_janela_editar(self):
        """🛠️ INSERIDO: Captura a linha selecionada na Treeview e abre a tela de edição."""
        # 1. Verifica se o usuário selecionou alguma linha na tabela
        item_selecionado = self.tabela.selection()
        
        if not item_selecionado:
            Messagebox.show_warning("Por favor, selecione um produto na tabela antes de clicar em Editar.", "Nenhum Item Selecionado")
            return

        # 2. Pega os valores reais da linha selecionada
        valores = self.tabela.item(item_selecionado[0], "values")
        
        # 3. Monta o dicionário com as 7 colunas esperadas pelo formulário de edição
        dados_produto = {
            "id": valores[0],
            "codigo": valores[1],
            "lente": valores[2],
            "tratamento": valores[3],
            "indice": valores[4],
            "diametro": valores[5],
            "quantidade": valores[6]
        }

        # 4. Abre a janela de edição passando a tela atual (self) e os dados do produto
        JanelaEditarEstoque(self, dados_produto)

    def criar_widgets(self):
        # Container principal que segura a tabela e botões dentro deste frame
        container_principal = tb.Frame(self, bootstyle="white")
        container_principal.pack(fill="both", expand=True, padx=20, pady=20)

        # Monta a tabela (Esquerda) e os Botões (Direita)
        self.frame_tabela(container_principal)
        self.frame_botoes(container_principal)

    def frame_tabela(self, master_frame):
        # Frame da tabela que vai expandir e ocupar o lado esquerdo
        itens_frame = tb.Frame(master_frame, width=1300, height=1000, bootstyle="primary")
        itens_frame.pack(side="left", fill="none", expand=False, padx=(0, 20), anchor="nw")
        itens_frame.pack_propagate(False)

        colunas = ("id", "codigo", "lente", "tratamento", "indice", "diametro", "quantidade")

        self.tabela = tb.Treeview(
            master=itens_frame, 
            columns=colunas, 
            show="headings", 
            bootstyle="primary"
        )

        # Configuração dos cabeçalhos textuais para o laboratório
        self.tabela.heading("id", text="ID", anchor=CENTER) 
        self.tabela.heading("codigo", text="Código", anchor=W)
        self.tabela.heading("lente", text="Lente", anchor=W)
        self.tabela.heading("tratamento", text="Tratamento", anchor=W) 
        self.tabela.heading("indice", text="Índice", anchor=CENTER)   
        self.tabela.heading("diametro", text="Ø Diâmetro(mm)", anchor=CENTER) 
        self.tabela.heading("quantidade", text="Quantidade", anchor=CENTER)

        # Configuração cirúrgica das larguras para caber tudo sem quebrar o layout
        self.tabela.column("id", width=60, minwidth=50, anchor=CENTER, stretch=False) 
        self.tabela.column("codigo", width=180, minwidth=260, anchor=W, stretch=False)
        self.tabela.column("lente", width=200, minwidth=180, anchor=W, stretch=True)  
        self.tabela.column("tratamento", width=200, minwidth=130, anchor=W, stretch=False) 
        self.tabela.column("indice", width=180, minwidth=160, anchor=CENTER, stretch=False)   
        self.tabela.column("diametro", width=180, minwidth=160, anchor=CENTER, stretch=False) 
        self.tabela.column("quantidade", width=180, minwidth=160, anchor=CENTER, stretch=False)

        scrollbar = tb.Scrollbar(itens_frame, orient=VERTICAL, command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=scrollbar.set)

        scrollbar.pack(side="right", fill="y")
        self.tabela.pack(side="left", fill="both", expand=True)

    def frame_botoes(self, master_frame):
        # Painel dos botões colado na direita
        botoes_frame = tb.Frame(master_frame, width=180, bootstyle="white")
        botoes_frame.pack(side="right", fill="y", padx=(10, 0))
        botoes_frame.pack_propagate(False) 

        botao_adicionar = tb.Button(
            botoes_frame, 
            text="Adicionar Item", 
            bootstyle="success",
            command=lambda: janela_adicionar_estoque(self) 
        )
        botao_adicionar.pack(fill="x", pady=(0, 10), ipady=4)

        # Mapeado corretamente para o método que adicionamos acima
        botao_editar = tb.Button(
            botoes_frame, 
            text="Editar Item", 
            bootstyle="warning", 
            command=self.abrir_janela_editar
        )
        botao_editar.pack(fill="x", pady=10, ipady=4)

        botao_remover = tb.Button(botoes_frame, text="Remover Item", bootstyle="danger")
        botao_remover.pack(fill="x", pady=10, ipady=4)

        botao_finalizar = tb.Button(botoes_frame, text="Finalizar Retirada", bootstyle="primary")
        botao_finalizar.pack(fill="x", pady=20, ipady=4)