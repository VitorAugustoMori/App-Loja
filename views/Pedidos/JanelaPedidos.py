import sqlite3
from datetime import datetime
import ttkbootstrap as tb
from ttkbootstrap.constants import *
from ttkbootstrap.dialogs import QueryDialog, Messagebox
from database.conexao import conectar_banco

class JanelaPedidos(tb.Frame):
    def __init__(self, parent):
        super().__init__(parent, bootstyle="white")
        self.parent = parent
        
        self.criar_widgets()
        self.atualizar_tabela_pedidos()

    def atualizar_tabela_pedidos(self):
        """Limpa a Treeview e busca todos os lotes de pedidos salvos no SQLite."""
        for item in self.tabela.get_children():
            self.tabela.delete(item)

        try:
            conexao = conectar_banco()
            cursor = conexao.cursor()
            
            # Busca os campos incluindo a nova coluna data_fechamento
            cursor.execute("SELECT id, data_criacao, data_fechamento, status, numero_nota FROM pedidos ORDER BY id DESC")
            pedidos = cursor.fetchall()
            conexao.close()

            for pedido in pedidos:
                id_pedido, data_abertura, data_fechamento, status, numero_nota = pedido
                
                # Trata campos vazios para exibição visual limpa
                fechamento_exibicao = data_fechamento if data_fechamento else "—"
                nota_exibicao = numero_nota if numero_nota else "—"
                
                self.tabela.insert("", END, values=(id_pedido, data_abertura, fechamento_exibicao, status, nota_exibicao))

        except Exception as e:
            Messagebox.show_error(
                f"Erro ao carregar os pedidos: {e}\n\nSe o erro persistir, certifique-se de recriar o arquivo do banco de dados.", 
                "Erro no Banco"
            )

    def fechar_pedido_fornecedor(self):
        """Busca o lote 'EM ABERTO', solicita o número do site do fornecedor e encerra o lote."""
        try:
            conexao = conectar_banco()
            cursor = conexao.cursor()

            cursor.execute("SELECT id FROM pedidos WHERE status = 'EM ABERTO' LIMIT 1")
            resultado = cursor.fetchone()

            if not resultado:
                Messagebox.show_warning("Não existe nenhum lote de pedido 'EM ABERTO' para ser fechado.", "Aviso")
                conexao.close()
                return

            id_pedido = resultado[0]

            caixa_texto = QueryDialog(
                prompt="Insira o número do pedido realizado no site do fornecedor:",
                title="Encerrar Lote de Compra",
                parent=self
            )
            caixa_texto.show()
            
            # O ttkbootstrap utiliza '.result' para retornar o valor digitado
            numero_site = caixa_texto.result

            # Valida se o usuário cancelou ou deixou o campo totalmente em branco
            if numero_site is None or not numero_site.strip():
                Messagebox.show_warning("Operação cancelada. O número do pedido no site é obrigatório para fechar o lote.", "Aviso")
                conexao.close()
                return

            # Pega a data atual do fechamento (Formato: Ano-Mês-Dia)
            data_atual = datetime.now().strftime("%Y-%m-%d")

            # Grava o fechamento e a data atual no banco de dados
            cursor.execute("""
                UPDATE pedidos 
                SET status = 'FECHADO', numero_nota = ?, data_fechamento = ? 
                WHERE id = ?
            """, (numero_site.strip(), data_atual, id_pedido))

            conexao.commit()
            conexao.close()

            Messagebox.show_info(f"Lote {id_pedido} encerrado com sucesso!\nRegistro do site: {numero_site}", "Lote Concluído")
            self.atualizar_tabela_pedidos()

        except Exception as e:
            Messagebox.show_error(f"Erro ao encerrar o lote do pedido: {e}", "Erro")

    def ver_detalhes_pedido(self, event=None):
        """Abre uma janela rápida listando as lentes que fazem parte do pedido selecionado."""
        # 🧠 Se disparado por duplo clique, identifica a linha pela coordenada Y do mouse
        if event:
            id_linha = self.tabela.identify_row(event.y)
            if not id_linha:
                return
            self.tabela.selection_set(id_linha)
            self.tabela.focus(id_linha)
        else:
            item_selecionado = self.tabela.selection()
            if not item_selecionado:
                Messagebox.show_warning("Selecione um pedido na tabela para ver os detalhes.", "Aviso")
                return
            id_linha = item_selecionado[0]

        # Captura os dados diretamente da linha identificada
        valores_linha = self.tabela.item(id_linha, "values")
        id_pedido = valores_linha[0]
        status_pedido = valores_linha[3]
        numero_nota = valores_linha[4]

        # 🏷️ Regra de Negócio: Determina dinamicamente o título do popup
        if str(status_pedido).upper() == "EM ABERTO":
            titulo_dinamico = "Pedido: Em Aberto"
        else:
            titulo_dinamico = f"Pedido: {numero_nota}" if numero_nota and numero_nota != "—" else "Pedido: Fechado"

        # Instancia primeiro a janela popup
        popup = tb.Toplevel(self)
        popup.title(titulo_dinamico)
        
        # 🖥️ CÁLCULO DE CENTRALIZAÇÃO DA TELA
        largura_popup = 850
        altura_popup = 450
        
        largura_tela = popup.winfo_screenwidth()
        altura_tela = popup.winfo_screenheight()
        
        # Ponto central exato baseado no monitor do sistema
        pos_x = int((largura_tela - largura_popup) / 2)
        pos_y = int((altura_tela - altura_popup) / 2)
        
        # Aplica o formato correto de Geometria: LarguraxAltura+X+Y
        popup.geometry(f"{largura_popup}x{altura_popup}+{pos_x}+{pos_y}")
        
        popup.resizable(False, False)
        popup.grab_set() 

        # Rótulo interno informativo do lote de controle
        lbl_pop = tb.Label(
            popup, 
            text=f"Lentes Relacionadas ao Lote #{id_pedido} ({status_pedido})", 
            font=("Arial", 12, "bold"), 
            bootstyle="primary"
        )
        lbl_pop.pack(pady=(15, 5))

        frame_popup_tabela = tb.Frame(popup)
        frame_popup_tabela.pack(fill="both", expand=True, padx=20, pady=15)

        colunas_itens = ("codigo", "lente", "tratamento", "indice", "diametro", "qtd")
        tabela_itens = tb.Treeview(frame_popup_tabela, columns=colunas_itens, show="headings", bootstyle="secondary")
        
        tabela_itens.heading("codigo", text="Código", anchor=W)
        tabela_itens.heading("lente", text="Lente", anchor=W)
        tabela_itens.heading("tratamento", text="Tratamento", anchor=W)
        tabela_itens.heading("indice", text="Índice", anchor=CENTER)
        tabela_itens.heading("diametro", text="Ø Diâmetro", anchor=CENTER)
        tabela_itens.heading("qtd", text="Qtd", anchor=CENTER)

        tabela_itens.column("codigo", width=140, anchor=W)
        tabela_itens.column("lente", width=200, anchor=W)
        tabela_itens.column("tratamento", width=160, anchor=W)
        tabela_itens.column("indice", width=90, anchor=CENTER)
        tabela_itens.column("diametro", width=90, anchor=CENTER)
        tabela_itens.column("qtd", width=70, anchor=CENTER)
        
        scroll_pop = tb.Scrollbar(frame_popup_tabela, orient=VERTICAL, command=tabela_itens.yview)
        tabela_itens.configure(yscrollcommand=scroll_pop.set)
        
        scroll_pop.pack(side="right", fill="y")
        tabela_itens.pack(side="left", fill="both", expand=True)

        try:
            conexao = conectar_banco()
            cursor = conexao.cursor()
            cursor.execute("""
                SELECT codigo_lente, lente, tratamento, indice, diametro, quantidade 
                FROM itens_pedido 
                WHERE id_pedido = ?
            """, (id_pedido,))
            itens = cursor.fetchall()
            conexao.close()

            for item in itens:
                tabela_itens.insert("", END, values=item)
        except Exception as e:
            Messagebox.show_error(f"Erro ao carregar itens: {e}", "Erro")

    def criar_widgets(self):
        container_principal = tb.Frame(self, bootstyle="white")
        container_principal.pack(fill="both", expand=True, padx=20, pady=20)

        lbl_titulo = tb.Label(
            container_principal, 
            text="Gerenciamento de Pedidos (Lotes de Compra)", 
            font=("Arial", 16, "bold"), 
            bootstyle="primary"
        )
        lbl_titulo.pack(anchor="w", pady=(0, 20))

        self.frame_tabela(container_principal)
        self.frame_botoes(container_principal)

    def frame_tabela(self, master_frame):
        pedidos_frame = tb.Frame(master_frame, width=1300, height=850, bootstyle="primary")
        pedidos_frame.pack(side="left", fill="none", expand=False, padx=(0, 20), anchor="nw")
        pedidos_frame.pack_propagate(False)

        colunas = ("id", "data_criacao", "data_fechamento", "status", "numero_nota")
        self.tabela = tb.Treeview(master=pedidos_frame, columns=colunas, show="headings", bootstyle="primary")

        self.tabela.heading("id", text="ID Lote", anchor=CENTER) 
        self.tabela.heading("data_criacao", text="Abertura", anchor=CENTER)
        self.tabela.heading("data_fechamento", text="Fechamento", anchor=CENTER) 
        self.tabela.heading("status", text="Status do Lote", anchor=CENTER)
        self.tabela.heading("numero_nota", text="Nº Pedido (Site Fornecedor)", anchor=W) 

        self.tabela.column("id", width=100, anchor=CENTER, stretch=False) 
        self.tabela.column("data_criacao", width=160, anchor=CENTER, stretch=False)
        self.tabela.column("data_fechamento", width=160, anchor=CENTER, stretch=False) 
        self.tabela.column("status", width=180, anchor=CENTER, stretch=False)  
        self.tabela.column("numero_nota", width=300, anchor=W, stretch=True) 

        # Vincula o evento de duplo clique
        self.tabela.bind("<Double-1>", self.ver_detalhes_pedido)

        scrollbar = tb.Scrollbar(pedidos_frame, orient=VERTICAL, command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tabela.pack(side="left", fill="both", expand=True)

    def frame_botoes(self, master_frame):
        botoes_frame = tb.Frame(master_frame, width=220, bootstyle="white")
        botoes_frame.pack(side="right", fill="y", padx=(10, 0))
        botoes_frame.pack_propagate(False) 

        tb.Button(
            botoes_frame, 
            text="Ver Itens do Lote", 
            bootstyle="secondary", 
            command=self.ver_detalhes_pedido
        ).pack(fill="x", pady=(0, 15), ipady=4)
        
        tb.Button(
            botoes_frame, 
            text="Fechar Lote de Pedido", 
            bootstyle="success", 
            command=self.fechar_pedido_fornecedor
        ).pack(fill="x", pady=15, ipady=4)

        tb.Button(
            botoes_frame, 
            text="Atualizar Tabela", 
            bootstyle="info-link", 
            command=self.atualizar_tabela_pedidos
        ).pack(fill="x", pady=15, ipady=4)