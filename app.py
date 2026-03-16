from flask import Flask, render_template, request, jsonify
from models import Pedido, Loja
from database import init_db
from correios_api import CorreiosAPI
from shopee_api import ShopeeAPI, RastreamentoLojas
from rastreamento_unificado import RastreamentoUnificado
from modo_demo import ModoDemo

app = Flask(__name__)

# Inicializar banco de dados
init_db()

# ===== ROTAS DO SITE =====

@app.route('/')
def index():
    """Página principal com o formulário de rastreamento"""
    return render_template('index.html')

# ===== ROTAS DA API =====

# 1. Rastrear pedido por código (busca no banco local OU nas APIs externas)
@app.route('/api/rastrear/<codigo>', methods=['GET'])
def rastrear_pedido(codigo):
    # Limpar código
    codigo_limpo = codigo.strip().upper()
    
    # Tentar múltiplas APIs para códigos de transportadora
    # Códigos que parecem ser de transportadora (contêm letras + números, especialmente os que terminam com BR)
    if any(sufixo in codigo_limpo for sufixo in ['BR', 'AA', 'JD', 'AZ']) or \
       any(prefixo in codigo_limpo for prefixo in ['SP', 'JO', 'JP', 'JH', 'JT']):
        
        # Primeiro, tentar API dos Correios
        resultado_correios = CorreiosAPI.rastrear(codigo_limpo)
        
        if resultado_correios and 'historico' in resultado_correios and resultado_correios.get('historico'):
            return jsonify({
                'pedido': {
                    'codigo_rastreio': resultado_correios.get('codigo', codigo),
                    'cliente': 'Rastreamento externo',
                    'produto': 'Encomenda',
                    'loja': 'Correios/Transportadora',
                    'valor': 0,
                    'status': resultado_correios.get('status', 'Em trânsito'),
                    'data_criacao': resultado_correios['historico'][-1]['data'] if resultado_correios.get('historico') else '',
                    'ultima_atualizacao': resultado_correios['historico'][0]['data'] if resultado_correios.get('historico') else ''
                },
                'historico': resultado_correios.get('historico', []),
                'origem': resultado_correios.get('origem', 'Correios')
            })
        
        # Se não encontrou nos Correios, tentar Shopee
        resultado_shopee = ShopeeAPI.rastrear(codigo_limpo)
        
        if resultado_shopee and 'historico' in resultado_shopee and resultado_shopee.get('historico'):
            return jsonify({
                'pedido': {
                    'codigo_rastreio': resultado_shopee.get('codigo', codigo),
                    'cliente': 'Rastreamento externo',
                    'produto': 'Encomenda Shopee',
                    'loja': 'Shopee',
                    'valor': 0,
                    'status': resultado_shopee.get('status', 'Em trânsito'),
                    'data_criacao': resultado_shopee['historico'][-1]['data'] if resultado_shopee.get('historico') else '',
                    'ultima_atualizacao': resultado_shopee['historico'][0]['data'] if resultado_shopee.get('historico') else ''
                },
                'historico': resultado_shopee.get('historico', []),
                'origem': 'Shopee'
            })
        
        # Se nenhuma API externa funcionou, usar modo DEMO
        resultado_demo = ModoDemo.verificar_demo(codigo_limpo)
        
        if resultado_demo:
            return jsonify({
                'pedido': {
                    'codigo_rastreio': resultado_demo.get('codigo', codigo),
                    'cliente': 'Cliente Demo',
                    'produto': 'Produto Exemplo',
                    'loja': resultado_demo.get('loja', 'Loja Exemplo'),
                    'valor': 99.90,
                    'status': resultado_demo.get('status', 'Em trânsito'),
                    'data_criacao': '01/01/2025 10:00',
                    'ultima_atualizacao': resultado_demo['historico'][0]['data'] if resultado_demo.get('historico') else ''
                },
                'historico': resultado_demo.get('historico', []),
                'origem': resultado_demo.get('loja', 'Demo'),
                'demo': True,
                'mensagem': '⚠️ Modo demonstração - Dados de exemplo'
            })
    
    # Se não encontrou em nenhuma API externa, buscar no banco de dados local
    pedido = Pedido.get_by_codigo(codigo)
    
    if not pedido:
        # Retornar erro com sugestão
        return jsonify({
            'erro': 'Pedido não encontrado', 
            'codigo': codigo,
            'sugestao': 'Verifique se o código está correto. Códigos de transportadora geralmente terminam com AB123456789 BR (ex:BR)'
        }), 404
    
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

# 2. Rastrear apenas nos Correios (API externa)
@app.route('/api/correios/<codigo>', methods=['GET'])
def rastrear_correios(codigo):
    """Endpoint específico para rastrear apenas nos Correios"""
    resultado = CorreiosAPI.rastrear(codigo)
    
    if resultado:
        return jsonify(resultado)
    else:
        return jsonify({'erro': 'Código não encontrado nos Correios'}), 404

# 3. Rastrear em qualquer transportadora
@app.route('/api/rastrear/<transportadora>/<codigo>', methods=['GET'])
def rastrear_transportadora(transportadora, codigo):
    """Rastreia em uma transportadora específica"""
    
    # Se for Shopee
    if transportadora.lower() == 'shopee':
        resultado = ShopeeAPI.rastrear(codigo)
        if resultado and 'historico' in resultado:
            return jsonify({
                'pedido': {
                    'codigo_rastreio': resultado.get('codigo', codigo),
                    'cliente': 'Rastreamento externo',
                    'produto': 'Encomenda Shopee',
                    'loja': 'Shopee',
                    'valor': 0,
                    'status': resultado.get('status', 'Em trânsito'),
                    'data_criacao': resultado['historico'][-1]['data'] if resultado.get('historico') else '',
                    'ultima_atualizacao': resultado['historico'][0]['data'] if resultado.get('historico') else ''
                },
                'historico': resultado.get('historico', []),
                'origem': 'Shopee'
            })
        return jsonify({'erro': 'Código não encontrado na Shopee'}), 404
    
    # Para outras transportadoras, usar rastreamento unificado
    resultado = RastreamentoUnificado.rastrear(codigo)
    
    if resultado and 'historico' in resultado:
        return jsonify({
            'pedido': {
                'codigo_rastreio': resultado.get('codigo', codigo),
                'cliente': 'Rastreamento externo',
                'produto': 'Encomenda',
                'loja': transportadora,
                'valor': 0,
                'status': resultado.get('status', 'Em trânsito'),
                'data_criacao': resultado['historico'][-1]['data'] if resultado.get('historico') else '',
                'ultima_atualizacao': resultado['historico'][0]['data'] if resultado.get('historico') else ''
            },
            'historico': resultado.get('historico', []),
            'origem': resultado.get('servico', transportadora)
        })
    else:
        return jsonify({'erro': f'Rastreamento não encontrado na {transportadora}'}), 404

# 3.1 Endpoint específico para Shopee
@app.route('/api/shopee/<codigo>', methods=['GET'])
def rastrear_shopee(codigo):
    """Endpoint específico para rastrear apenas na Shopee"""
    resultado = ShopeeAPI.rastrear(codigo)
    
    if resultado and 'historico' in resultado:
        return jsonify(resultado)
    else:
        return jsonify({'erro': 'Código não encontrado na Shopee'}), 404

# 3.2 Detectar automaticamente a loja/transportadora
@app.route('/api/detectar/<codigo>', methods=['GET'])
def detectar_loja(codigo):
    """Detecta qual loja/transportadora pelo código"""
    loja = RastreamentoLojas.detectar_loja(codigo)
    return jsonify({
        'codigo': codigo,
        'loja_detectada': loja,
        'sugestao': f'Tente usar /api/rastrear/{loja.lower()}/{codigo}'
    })

# 4. Listar todos os pedidos (admin)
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

# 5. Criar novo pedido (para lojas)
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

# 6. Atualizar status do pedido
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

# 7. Listar lojas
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
    print("=" * 50)
    print("🚀 RASTREIO EXPRESS - Sistema de Rastreamento")
    print("=" * 50)
    print("🌐 Servidor iniciado em: http://localhost:5000")
    print("📦 Banco de dados: pedidos.db")
    print("🚚 API Correios: Integrada")
    print("=" * 50)
    app.run(debug=True, port=5000)

