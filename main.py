import ttkbootstrap as tb
from ttkbootstrap.constants import *
from views.inicio_view import InicioView
from ttkbootstrap.tooltip import ToolTip
from database.conexao import inicializar_banco # 🛠️ ADICIONADO: Importa a inicialização do seu banco

class GerenciadorEstoque(tb.Window):
    
    def __init__(self):
        super().__init__(themename="cosmo")
        self.title("Gerenciador de Estoque")
        self.state('zoomed')
        self.resizable(False, False)
        self.lift()
        self.carregar_telas()

    def carregar_telas(self):
        # Instancia a tela inicial passando 'self' (a janela principal)
        self.tela_inicial = InicioView(self)
        
        # Ocupa 100% da janela para o menu colar no canto
        self.tela_inicial.place(relx=0, rely=0, relwidth=1, relheight=1)


if __name__ == "__main__":
    # 🛠️ ADICIONADO: Força a criação do arquivo e da tabela 'estoque' antes de abrir o app
    inicializar_banco() 

    app = GerenciadorEstoque()
    app.mainloop()