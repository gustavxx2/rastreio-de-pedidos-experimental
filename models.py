from database import get_db_connection
from datetime import datetime

class Pedido:
    def __init__(self, codigo_rastreio, cliente_nome, cliente_email, produto, valor, status, loja):
        self.codigo_rastreio = codigo_rastreio
        self.cliente_nome = cliente_nome
        self.cliente_email = cliente_email
        self.produto = produto
        self.valor = valor
        self.status = status
        self.loja = loja
        self.data_criacao = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.data_atualizacao = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    def save(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO pedidos (codigo_rastreio, cliente_nome, cliente_email, produto, valor, status, loja, data_criacao, data_atualizacao)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (self.codigo_rastreio, self.cliente_nome, self.cliente_email, self.produto, self.valor, self.status, self.loja, self.data_criacao, self.data_atualizacao))
        
        pedido_id = cursor.lastrowid
        
        # Adicionar primeira atualização de status
        cursor.execute('''
            INSERT INTO atualizacoes (pedido_id, status, descricao, data_atualizacao)
            VALUES (?, ?, ?, ?)
        ''', (pedido_id, self.status, 'Pedido registrado no sistema', self.data_atualizacao))
        
        conn.commit()
        conn.close()
        return pedido_id
    
    @staticmethod
    def get_by_codigo(codigo_rastreio):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM pedidos WHERE codigo_rastreio = ?', (codigo_rastreio,))
        pedido = cursor.fetchone()
        conn.close()
        return pedido
    
    @staticmethod
    def get_all():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM pedidos ORDER BY data_criacao DESC')
        pedidos = cursor.fetchall()
        conn.close()
        return pedidos
    
    @staticmethod
    def get_atualizacoes(pedido_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM atualizacoes WHERE pedido_id = ? ORDER BY data_atualizacao DESC', (pedido_id,))
        atualizacoes = cursor.fetchall()
        conn.close()
        return atualizacoes
    
    @staticmethod
    def adicionar_atualizacao(pedido_id, status, descricao, local=None):
        conn = get_db_connection()
        cursor = conn.cursor()
        data_atualizacao = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        cursor.execute('''
            INSERT INTO atualizacoes (pedido_id, status, descricao, local, data_atualizacao)
            VALUES (?, ?, ?, ?, ?)
        ''', (pedido_id, status, descricao, local, data_atualizacao))
        
        cursor.execute('''
            UPDATE pedidos SET status = ?, data_atualizacao = ? WHERE id = ?
        ''', (status, data_atualizacao, pedido_id))
        
        conn.commit()
        conn.close()


class Loja:
    @staticmethod
    def get_all():
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM lojas')
        lojas = cursor.fetchall()
        conn.close()
        return lojas

