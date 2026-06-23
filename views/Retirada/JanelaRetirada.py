import ttkbootstrap as tb
from ttkbootstrap.constants import *
from views.Retirada.JanelaAdicionar import JanelaAdicionar
from ttkbootstrap.dialogs import Messagebox
# 🛠️ IMPORTANTE: Importa a conexão para manipulação direta das tabelas
from database.conexao import conectar_banco 

class JanelaRetirada(tb.Frame):
    def __init__(self, parent):
        super().__init__(parent, bootstyle="white")
        
        # 🛒 O carrinho de retirada começa totalmente vazio
        # Cada item aqui dentro será um dicionário contendo os dados reais da lente + a Qtd separada
        self.itens_carrinho = []  

        self.criar_widgets()

    def atualizar_tabela_carrinho(self):
        """Limpa a Treeview e relê todos os dados do carrinho de retiradas."""
        # 1. Limpa o que estava na tabela antes
        for item in self.tabela.get_children():
            self.tabela.delete(item)
            
        # 2. Insere linha por linha com a estrutura exata do laboratório
        for item in self.itens_carrinho:
            id_banco = item.get("id")
            codigo = item.get("codigo")
            lente = item.get("lente")
            tratamento = item.get("tratamento")
            indice = item.get("indice", 0.0)
            diametro = item.get("diametro", 0)
            
            # Aqui pegamos a quantidade que foi solicitada para SAÍDA no checkout
            qtd_retirada = item.get("quantidade_retirada", 1)
            
            self.tabela.insert("", END, values=(id_banco, codigo, lente, tratamento, indice, diametro, qtd_retirada))

    def adicionar_produto_ao_carrinho(self, produto_banco, quantidade_pedida):
        """
        Método chamado pelo popup JanelaAdicionar.
        Adiciona ou soma a quantidade de um produto selecionado vindo do SQLite.
        """
        # Se o produto já foi bipado/adicionado antes, apenas soma a quantidade para não duplicar linhas
        for item in self.itens_carrinho:
            if item["id"] == produto_banco["id"]:
                item["quantidade_retirada"] += quantidade_pedida
                self.atualizar_tabela_carrinho()
                return

        # Se for um item inédito na lista, faz uma cópia e anexa a quantidade da retirada
        novo_item = produto_banco.copy()
        novo_item["quantidade_retirada"] = quantidade_pedida
        
        self.itens_carrinho.append(novo_item)
        self.atualizar_tabela_carrinho()

    def remover_item_carrinho(self):
        """Remove o item selecionado da lista visual de retirada."""
        item_selecionado = self.tabela.selection()
        if not item_selecionado:
            Messagebox.show_warning("Por favor, selecione um item na tabela antes de clicar em Remover.", "Nenhum Item Selecionado")
            return
            
        # Descobre a posição do índice na Treeview e remove da nossa lista da memória
        index = self.tabela.index(item_selecionado[0])
        self.itens_carrinho.pop(index)
        
        self.atualizar_tabela_carrinho()

    def finalizar_retirada_no_banco(self):
        """
        ⚡ LÓGICA DO BANCO DE DADOS:
        1. Subtrai as quantidades da tabela 'estoque' (evitando valores negativos).
        2. Localiza um lote de pedido 'EM ABERTO' ou cria um se não existir.
        3. Registra/acumula as lentes em 'itens_pedido' para reposição.
        """
        if not self.itens_carrinho:
            Messagebox.show_warning("O carrinho está vazio. Adicione itens antes de finalizar.", "Carrinho Vazio")
            return
            
        try:
            conexao = conectar_banco()
            cursor = conexao.cursor()

            # --- PASSO 1: Buscar Lote Ativo ou Criar um Novo ---
            cursor.execute("SELECT id FROM pedidos WHERE status = 'EM ABERTO' LIMIT 1")
            resultado_pedido = cursor.fetchone()

            if resultado_pedido:
                id_pedido = resultado_pedido[0]
            else:
                # Se não houver lote aberto, inicia um automaticamente
                cursor.execute("INSERT INTO pedidos (status) VALUES ('EM ABERTO')")
                id_pedido = cursor.lastrowid

            # --- PASSO 2: Processar itens e atualizar o estoque ---
            for item in self.itens_carrinho:
                id_lente = item["id"]
                codigo = item["codigo"]
                lente = item["lente"]
                tratamento = item["tratamento"]
                indice = item.get("indice", 0.0)
                diametro = item.get("diametro", 0)
                qtd_retirada = item["quantidade_retirada"]

                # 📉 Baixa física: Usa MAX(0, ...) para prevenir erros de estoque negativo
                cursor.execute("""
                    UPDATE estoque 
                    SET quantidade = MAX(0, quantidade - ?) 
                    WHERE id = ?
                """, (qtd_retirada, id_lente))

                # 📋 Atualização do pedido de compras para reposição
                # Verifica se a mesma lente já consta no lote aberto atual
                cursor.execute("""
                    SELECT id, quantidade FROM itens_pedido 
                    WHERE id_pedido = ? AND codigo_lente = ?
                """, (id_pedido, codigo))
                
                item_existente = cursor.fetchone()

                if item_existente:
                    # Se já estiver na lista de reposição, apenas soma a nova quantidade solicitada
                    id_item_pedido, qtd_atual = item_existente
                    cursor.execute("""
                        UPDATE itens_pedido 
                        SET quantidade = ? 
                        WHERE id = ?
                    """, (qtd_atual + qtd_retirada, id_item_pedido))
                else:
                    # Se for inédita no lote, cria um novo registro vinculado
                    cursor.execute("""
                        INSERT INTO itens_pedido (id_pedido, codigo_lente, lente, tratamento, indice, diametro, quantidade)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (id_pedido, codigo, lente, tratamento, indice, diametro, qtd_retirada))

            # Salva de forma definitiva no banco
            conexao.commit()
            conexao.close()

            Messagebox.show_info("Retirada concluída!\nO estoque físico foi baixado e os itens foram inseridos no lote de Pedidos.", "Sucesso")
            
            # Limpa o carrinho e atualiza o componente visual
            self.itens_carrinho.clear()
            self.atualizar_tabela_carrinho()

        except Exception as e:
            Messagebox.show_error(f"Erro ao processar baixa de materiais: {e}", "Erro no Banco")

    def criar_widgets(self):
        container_principal = tb.Frame(self, bootstyle="white")
        container_principal.pack(fill="both", expand=True, padx=20, pady=20)

        # Título principal estilizado
        lbl_titulo = tb.Label(
            container_principal, 
            text="Retirar Material do Estoque", 
            font=("Arial", 16, "bold"), 
            bootstyle="primary"
        )
        lbl_titulo.pack(anchor="w", pady=(0, 20))

        self.frame_tabela(container_principal)
        self.frame_botoes(container_principal)

    def frame_tabela(self, master_frame):
        # Frame da tabela ocupando o lado esquerdo de forma idêntica ao Estoque
        itens_frame = tb.Frame(master_frame, width=1300, height=850, bootstyle="primary")
        itens_frame.pack(side="left", fill="none", expand=False, padx=(0, 20), anchor="nw")
        itens_frame.pack_propagate(False)

        # 🛠️ IGUAL AO ESTOQUE: Estrutura exata de 7 colunas
        colunas = ("id", "codigo", "lente", "tratamento", "indice", "diametro", "quantidade")

        self.tabela = tb.Treeview(
            master=itens_frame, 
            columns=colunas, 
            show="headings", 
            bootstyle="primary"
        )

        # Cabeçalhos textuais sincronizados
        self.tabela.heading("id", text="ID", anchor=CENTER) 
        self.tabela.heading("codigo", text="Código", anchor=W)
        self.tabela.heading("lente", text="Lente", anchor=W)
        self.tabela.heading("tratamento", text="Tratamento", anchor=W) 
        self.tabela.heading("indice", text="Índice", anchor=CENTER)   
        self.tabela.heading("diametro", text="Ø Diâmetro(mm)", anchor=CENTER) 
        self.tabela.heading("quantidade", text="Qtd. Retirada", anchor=CENTER)

        # Configuração das larguras mantendo o padrão visual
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
        botoes_frame = tb.Frame(master_frame, width=180, bootstyle="white")
        botoes_frame.pack(side="right", fill="y", padx=(10, 0))
        botoes_frame.pack_propagate(False) 

        botao_adicionar = tb.Button(
            botoes_frame, 
            text="Adicionar Item", 
            bootstyle="success",
            command=lambda: JanelaAdicionar(self)
        )
        botao_adicionar.pack(fill="x", pady=(0, 10), ipady=4)

        botao_editar = tb.Button(botoes_frame, text="Editar Item", bootstyle="warning")
        botao_editar.pack(fill="x", pady=10, ipady=4)

        botao_remover = tb.Button(
            botoes_frame, 
            text="Remover Item", 
            bootstyle="danger",
            command=self.remover_item_carrinho
        )
        botao_remover.pack(fill="x", pady=10, ipady=4)

        botao_finalizar = tb.Button(
            botoes_frame, 
            text="Finalizar Dia", 
            bootstyle="primary",
            command=self.finalizar_retirada_no_banco
        )
        botao_finalizar.pack(fill="x", pady=20, ipady=4)