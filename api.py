from flask import Flask, request, jsonify
from models import Pedido, Loja
from database import init_db

app = Flask(__name__)

# Inicializar banco de dados
init_db()

# ===== ROTAS DA API =====

# 1. Rastrear pedido por código
@app.route('/api/rastrear/<codigo>', methods=['GET'])
def rastrear_pedido(codigo):
    pedido = Pedido.get_by_codigo(codigo)
    
    if not pedido:
        return jsonify({'erro': 'Pedido não encontrado', 'codigo': codigo}), 404
    
    atualizacoes = Pedido.get_atualizacoes(pedido['id'])
    
    return jsonify({
        'pedido': {
            'codigo_rastreio': pedido['codigo_rastreio'],
            'cliente': pedido['cliente_nome'],
            'produto': pedido['produto'],
            'loja': pedido['loja'],
            'valor': pedido['valor'],
            'status': pedido['status'],
            'data_criacao': pedido['data_criacao'],
            'ultima_atualizacao': pedido['data_atualizacao']
        },
        'historico': [
            {
                'status': a['status'],
                'descricao': a['descricao'],
                'local': a['local'],
                'data': a['data_atualizacao']
            } for a in atualizacoes
        ]
    })

# 2. Listar todos os pedidos (admin)
@app.route('/api/pedidos', methods=['GET'])
def listar_pedidos():
    pedidos = Pedido.get_all()
    return jsonify([
        {
            'codigo_rastreio': p['codigo_rastreio'],
            'cliente': p['cliente_nome'],
            'produto': p['produto'],
            'loja': p['loja'],
            'status': p['status'],
            'data_criacao': p['data_criacao']
        } for p in pedidos
    ])

# 3. Criar novo pedido (para lojas)
@app.route('/api/pedidos', methods=['POST'])
def criar_pedido():
    dados = request.json
    
    required_fields = ['codigo_rastreio', 'cliente_nome', 'cliente_email', 'produto', 'valor', 'loja']
    for field in required_fields:
        if field not in dados:
            return jsonify({'erro': f'Campo {field} é obrigatório'}), 400
    
    try:
        pedido = Pedido(
            codigo_rastreio=dados['codigo_rastreio'],
            cliente_nome=dados['cliente_nome'],
            cliente_email=dados['cliente_email'],
            produto=dados['produto'],
            valor=float(dados['valor']),
            status='Pendente',
            loja=dados['loja']
        )
        pedido.save()
        return jsonify({'mensagem': 'Pedido criado com sucesso', 'codigo': dados['codigo_rastreio']}), 201
    except Exception as e:
        return jsonify({'erro': str(e)}), 400

# 4. Atualizar status do pedido
@app.route('/api/pedidos/<codigo>/atualizar', methods=['PUT'])
def atualizar_pedido(codigo):
    dados = request.json
    
    if 'status' not in dados or 'descricao' not in dados:
        return jsonify({'erro': 'Campos status e descricao são obrigatórios'}), 400
    
    pedido = Pedido.get_by_codigo(codigo)
    if not pedido:
        return jsonify({'erro': 'Pedido não encontrado'}), 404
    
    try:
        Pedido.adicionar_atualizacao(
            pedido_id=pedido['id'],
            status=dados['status'],
            descricao=dados['descricao'],
            local=dados.get('local')
        )
        return jsonify({'mensagem': 'Status atualizado com sucesso'}), 200
    except Exception as e:
        return jsonify({'erro': str(e)}), 400

# 5. Listar lojas
@app.route('/api/lojas', methods=['GET'])
def listar_lojas():
    lojas = Loja.get_all()
    return jsonify([
        {
            'id': l['id'],
            'nome': l['nome'],
            'cnpj': l['cnpj']
        } for l in lojas
    ])

if __name__ == '__main__':
    app.run(debug=True, port=5000)

