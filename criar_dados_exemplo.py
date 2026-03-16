from database import init_db
from models import Pedido
from datetime import datetime, timedelta

# Inicializar banco de dados
init_db()

print("=" * 50)
print("📦 CRIANDO PEDIDOS DE EXEMPLO")
print("=" * 50)

# Criar pedidos de exemplo
pedidos_exemplo = [
    {
        'codigo_rastreio': 'RA123456789BR',
        'cliente_nome': 'João Silva',
        'cliente_email': 'joao@email.com',
        'produto': 'Smartphone Samsung Galaxy S21',
        'valor': 2999.90,
        'status': 'Entregue',
        'loja': 'Magazine Luiza',
        'atualizacoes': [
            {'status': 'Pendente', 'descricao': 'Pedido registrado no sistema', 'local': None},
            {'status': 'Processando', 'descricao': 'Pagamento confirmado', 'local': None},
            {'status': 'Enviado', 'descricao': 'Pedido enviado para transportadora', 'local': 'CD São Paulo'},
            {'status': 'Em Trânsito', 'descricao': 'Em rota de entrega', 'local': 'São Paulo - SP'},
            {'status': 'Entregue', 'descricao': 'Pedido entregue ao destinatário', 'local': 'São Paulo - SP'}
        ]
    },
    {
        'codigo_rastreio': 'RA987654321BR',
        'cliente_nome': 'Maria Santos',
        'cliente_email': 'maria@email.com',
        'produto': 'Notebook Dell Inspiron 15',
        'valor': 4599.00,
        'status': 'Em Trânsito',
        'loja': 'Americanas',
        'atualizacoes': [
            {'status': 'Pendente', 'descricao': 'Pedido registrado no sistema', 'local': None},
            {'status': 'Processando', 'descricao': 'Pagamento confirmado', 'local': None},
            {'status': 'Enviado', 'descricao': 'Pedido enviado para transportadora', 'local': 'CD Belo Horizonte'},
            {'status': 'Em Trânsito', 'descricao': 'Em rota de entrega', 'local': 'Belo Horizonte - MG'}
        ]
    },
    {
        'codigo_rastreio': 'RA456789123BR',
        'cliente_nome': 'Pedro Oliveira',
        'cliente_email': 'pedro@email.com',
        'produto': 'Fone de Ouvido Bluetooth JBL',
        'valor': 299.90,
        'status': 'Processando',
        'loja': 'Shopee',
        'atualizacoes': [
            {'status': 'Pendente', 'descricao': 'Pedido registrado no sistema', 'local': None},
            {'status': 'Processando', 'descricao': 'Pagamento confirmado', 'local': None}
        ]
    }
]

for dados in pedidos_exemplo:
    # Verificar se pedido já existe
    existente = Pedido.get_by_codigo(dados['codigo_rastreio'])
    
    if existente:
        print(f"⏭️  Pulando: {dados['codigo_rastreio']} (já existe)")
        continue
    
    # Criar pedido
    pedido = Pedido(
        codigo_rastreio=dados['codigo_rastreio'],
        cliente_nome=dados['cliente_nome'],
        cliente_email=dados['cliente_email'],
        produto=dados['produto'],
        valor=dados['valor'],
        status=dados['status'],
        loja=dados['loja']
    )
    
    # Salvar pedido (isso cria a primeira atualização)
    pedido_id = pedido.save()
    
    # Adicionar atualizações subsequentes
    from database import get_db_connection
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Remover a primeira atualização (criada automaticamente)
    cursor.execute('DELETE FROM atualizacoes WHERE pedido_id = ?', (pedido_id,))
    conn.commit()
    
    # Inserir todas as atualizações na ordem correta
    base_data = datetime.now()
    for i, atualizacao in enumerate(dados['atualizacoes']):
        data = base_data - timedelta(days=(len(dados['atualizacoes']) - i - 1) * 2)
        cursor.execute('''
            INSERT INTO atualizacoes (pedido_id, status, descricao, local, data_atualizacao)
            VALUES (?, ?, ?, ?, ?)
        ''', (pedido_id, atualizacao['status'], atualizacao['descricao'], atualizacao.get('local'), data.strftime('%Y-%m-%d %H:%M:%S')))
    
    conn.commit()
    conn.close()
    
    print(f"✅ Criado: {dados['codigo_rastreio']} - {dados['produto']}")

print("=" * 50)
print("📋 CÓDIGOS PARA TESTAR:")
print("=" * 50)
print("  • RA123456789BR - Pedido entregue")
print("  • RA987654321BR - Pedido em trânsito")
print("  • RA456789123BR - Pedido em processamento")
print("=" * 50)

