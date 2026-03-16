import sqlite3
from datetime import datetime

def init_db():
    """Inicializa o banco de dados SQLite"""
    conn = sqlite3.connect('pedidos.db')
    cursor = conn.cursor()
    
    # Tabela de pedidos
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_rastreio TEXT UNIQUE NOT NULL,
            cliente_nome TEXT NOT NULL,
            cliente_email TEXT NOT NULL,
            produto TEXT NOT NULL,
            valor REAL NOT NULL,
            status TEXT NOT NULL,
            data_criacao TEXT NOT NULL,
            data_atualizacao TEXT NOT NULL,
            loja TEXT NOT NULL
        )
    ''')
    
    # Tabela de atualizações de status
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS atualizacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pedido_id INTEGER NOT NULL,
            status TEXT NOT NULL,
            descricao TEXT NOT NULL,
            local TEXT,
            data_atualizacao TEXT NOT NULL,
            FOREIGN KEY (pedido_id) REFERENCES pedidos (id)
        )
    ''')
    
    # Tabela de lojas
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lojas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            cnpj TEXT UNIQUE,
            api_key TEXT UNIQUE
                   
        )
    ''')
    
    # Inserir lojas de exemplo
    cursor.execute('INSERT OR IGNORE INTO lojas (nome, cnpj, api_key) VALUES (?, ?, ?)',
                   ('Magazine Luiza', '00.000.000/0001-00', 'ml_api_key_123'))
    cursor.execute('INSERT OR IGNORE INTO lojas (nome, cnpj, api_key) VALUES (?, ?, ?)',
                   ('Americanas', '00.000.000/0002-00', 'am_api_key_456'))
    cursor.execute('INSERT OR IGNORE INTO lojas (nome, cnpj, api_key) VALUES (?, ?, ?)',
                   ('Shopee', '00.000.000/0003-00', 'sh_api_key_789'))
    
    conn.commit()
    conn.close()
    print("Banco de dados inicializado com sucesso!")

def get_db_connection():
    """Retorna uma conexão com o banco de dados"""
    conn = sqlite3.connect('pedidos.db')
    conn.row_factory = sqlite3.Row
    return conn

if __name__ == '__main__':
    init_db()

