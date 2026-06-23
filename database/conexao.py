import sqlite3
import os

def conectar_banco():
    """Descobre o caminho correto e conecta ao banco de dados SQLite."""
    diretorio_atual = os.path.dirname(os.path.abspath(__file__))
    caminho_banco = os.path.join(diretorio_atual, "estoque.db")
    
    conexao = sqlite3.connect(caminho_banco)
    return conexao

def inicializar_banco():
    """Cria as tabelas necessárias e atualiza colunas antigas caso necessário."""
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    # 1. Criação/Garantia das tabelas estruturais
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS estoque (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE NOT NULL,
            lente TEXT NOT NULL,
            tratamento TEXT NOT NULL,
            indice REAL DEFAULT 0.0,
            diametro INTEGER DEFAULT 0,
            quantidade INTEGER DEFAULT 0
        );
        
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            data_criacao TEXT DEFAULT (CURRENT_DATE),
            data_fechamento TEXT,             
            status TEXT DEFAULT 'EM ABERTO',
            numero_nota TEXT                 
        );

        CREATE TABLE IF NOT EXISTS itens_pedido (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_pedido INTEGER,
            codigo_lente TEXT,
            lente TEXT,
            tratamento TEXT,
            indice REAL,
            diametro INTEGER,
            quantidade INTEGER,
            FOREIGN KEY(id_pedido) REFERENCES pedidos(id)
        );
    """)
    
    # 🛠️ Executa a alteração na tabela existente se necessário
    try:
        cursor.execute("ALTER TABLE pedidos ADD COLUMN data_fechamento TEXT;")
        conexao.commit()
        print("Coluna 'data_fechamento' adicionada com sucesso à tabela existente!")
    except sqlite3.OperationalError:
        # Se a coluna já existir, ele ignora sem dar erro
        pass

    conexao.close()
    print("Banco de dados inicializado com sucesso (Pronto para uso)!")

def buscar_todos_produtos():
    """Busca os produtos do banco e transforma no formato de lista de dicionários para o Tkinter."""
    conexao = conectar_banco()
    cursor = conexao.cursor()
    
    cursor.execute("SELECT id, codigo, lente, tratamento, indice, diametro, quantidade FROM estoque")
    linhas = cursor.fetchall()
    
    conexao.close()
    
    return [
        {
            "id": row[0],
            "codigo": row[1], 
            "lente": row[2],
            "tratamento": row[3],
            "indice": row[4],
            "diametro": row[5],
            "quantidade": row[6]
        } for row in linhas
    ]