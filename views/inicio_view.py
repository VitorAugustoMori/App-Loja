import os
import ttkbootstrap as tb
from PIL import Image, ImageTk
from views.Retirada.JanelaRetirada import JanelaRetirada
from views.estoque.janela_estoque import JanelaEstoque
# 🛠️ CORRIGIDO: Importação ativada para o sistema reconhecer a nova view
from views.Pedidos.JanelaPedidos import JanelaPedidos 
from ttkbootstrap.tooltip import ToolTip

class InicioView(tb.Frame):
    def __init__(self, parent):
        super().__init__(parent, bootstyle="white")
        self.parent = parent
        
        self.pack(fill="both", expand=True)
        diretorio_atual = os.path.dirname(os.path.abspath(__file__))
        self.pasta_assets = os.path.abspath(os.path.join(diretorio_atual, "..", "assets"))

        # 1. MENU LATERAL (Esquerda)
        self.menu_lateral = tb.Frame(self, width=120, bootstyle="white")
        self.menu_lateral.pack(side="left", fill="y", padx=5)
        self.menu_lateral.pack_propagate(False) 

        # 2. LINHA VERTICAL SEPARADORA (Azul)
        self.linha_azul = tb.Frame(self, width=4, bootstyle="primary")
        self.linha_azul.pack(side="left", fill="y")

        # 3. CONTAINER DE ROTAS (Direita)
        self.container_rotas = tb.Frame(self, bootstyle="white")
        self.container_rotas.pack(side="right", expand=True, fill="both")

        # 🧠 VITAL: Instancia as telas UMA ÚNICA VEZ para persistirem na memória
        # 🛠️ CORRIGIDO: Adicionada a JanelaPedidos na inicialização global do app
        self.telas = {
            "retirada": JanelaRetirada(self.container_rotas),
            "estoque": JanelaEstoque(self.container_rotas),
            "pedidos": JanelaPedidos(self.container_rotas) 
        }
        self.rota_ativa = None

        # RENDERIZA OS BOTÕES DO MENU
        self.criar_botao_limpar()
        self.retirada()
        self.estoque()
        self.pedidos() 

    def navegar_para(self, nome_da_view):
        """ Oculta a tela ativa atual e exibe a nova sem destruir seus dados """
        if nome_da_view not in self.telas:
            return

        # Se já houver uma tela aberta, apenas tira ela da visualização (sem destruir!)
        if self.rota_ativa:
            self.rota_ativa.pack_forget()

        # Define a nova rota ativa e manda ela preencher a tela
        self.rota_ativa = self.telas[nome_da_view]
        self.rota_ativa.pack(fill="both", expand=True)

        # 🔄 SINCRONIZAÇÃO AUTOMÁTICA: Recarrega as tabelas ao alternar de aba
        if nome_da_view == "pedidos" and hasattr(self.rota_ativa, "atualizar_tabela_pedidos"):
            self.rota_ativa.atualizar_tabela_pedidos()

        if nome_da_view == "retirada" and hasattr(self.rota_ativa, "atualizar_tabela_carrinho"):
            self.rota_ativa.atualizar_tabela_carrinho()

    def ocultar_tela_direita(self):
        """ Oculta a tela ativa sem apagá-la da memória (Equivalente ao antigo limpar) """
        if self.rota_ativa:
            self.rota_ativa.pack_forget()
            self.rota_ativa = None

    def criar_botao_limpar(self):
        try:
            image_home = Image.open(os.path.join(self.pasta_assets, "Retirada.png")) 
            image_redimensionada = image_home.resize((50, 50), Image.Resampling.LANCZOS) 
            self.home_img = ImageTk.PhotoImage(image_redimensionada)
            
            lbl_limpar = tb.Label(
                self.menu_lateral, 
                image=self.home_img, 
                bootstyle="white",
                cursor="hand2",
                anchor='center'
            )
        except:
            lbl_limpar = tb.Label(
                self.menu_lateral, 
                text="✖", 
                font=("Arial", 18, "bold"), 
                bootstyle="danger", 
                cursor="hand2",
                anchor='center'
            )

        lbl_limpar.bind("<Button-1>", lambda e: self.ocultar_tela_direita())
        lbl_limpar.place(x=40, y=20)
        ToolTip(lbl_limpar, text="Fechar tela atual / Início")

    def retirada(self):
        caminho_img = os.path.join(self.pasta_assets, "Retirada.png")
        try:           
            image_retirada = Image.open(caminho_img)
            image_redimensionada = image_retirada.resize((90, 90), Image.Resampling.LANCZOS)
            self.retirada_img = ImageTk.PhotoImage(image_redimensionada)

            lbl_retirada = tb.Label(
                self.menu_lateral, 
                image=self.retirada_img, 
                compound="top",
                bootstyle="white",
                cursor="hand2",
                anchor="center"
            )
            lbl_retirada.bind("<Button-1>", lambda e: self.navegar_para("retirada"))
            lbl_retirada.place(relx=0.5, y=170, anchor='center')
            ToolTip(lbl_retirada, text="Retirada.")
        except Exception as e:
            print(f"Erro ao carregar imagem do botão retirada: {e}")

    def estoque(self):
        caminho_img = os.path.join(self.pasta_assets, "estoque.png")
        try:           
            image_estoque = Image.open(caminho_img)
            image_redimensionada = image_estoque.resize((90, 90), Image.Resampling.LANCZOS)
            self.img_estoque = ImageTk.PhotoImage(image_redimensionada)

            lbl_estoque = tb.Label(
                self.menu_lateral, 
                image=self.img_estoque, 
                compound="top",
                bootstyle="white",
                cursor="hand2",
                anchor="center"
            )
            lbl_estoque.bind("<Button-1>", lambda e: self.navegar_para("estoque"))
            lbl_estoque.place(relx=0.58, y=300, anchor='center')
            ToolTip(lbl_estoque, text="Estoque.")
        except Exception as e:
            print(f"Erro ao carregar imagem do botão estoque: {e}")

    def pedidos(self):
        """ Botão para a nova tela de gerenciamento de pedidos acumulados """
        caminho_img = os.path.join(self.pasta_assets, "pedidos.png") 
        try:
            image_pedidos = Image.open(caminho_img)
            image_redimensionada = image_pedidos.resize((90, 90), Image.Resampling.LANCZOS)
            self.img_pedidos = ImageTk.PhotoImage(image_redimensionada)

            lbl_pedidos = tb.Label(
                self.menu_lateral,
                image=self.img_pedidos,
                compound="top",
                bootstyle="white",
                cursor="hand2",
                anchor="center"
            )
            lbl_pedidos.bind("<Button-1>", lambda e: self.navegar_para("pedidos"))
            lbl_pedidos.place(relx=0.5, y=430, anchor='center') 
            ToolTip(lbl_pedidos, text="Pedidos de Compra.")
        except Exception as e:
            lbl_pedidos = tb.Label(
                self.menu_lateral,
                text="📋\nPedidos",
                font=("Arial", 10, "bold"),
                bootstyle="secondary",
                cursor="hand2",
                anchor="center"
            )
            lbl_pedidos.bind("<Button-1>", lambda e: self.navegar_para("pedidos"))
            lbl_pedidos.place(relx=0.5, y=430, anchor='center')
            ToolTip(lbl_pedidos, text="Pedidos de Compra.")