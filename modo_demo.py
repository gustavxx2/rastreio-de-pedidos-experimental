"""
Modo de demonstração para teste do sistema
Retorna dados de exemplo quando as APIs externas não funcionam
"""

class ModoDemo:
    """Sistema de rastreamento em modo demonstração"""
    
    # Dados de exemplo para demonstração
    PEDIDOS_DEMO = {
        #shopee
        'SP123456789BR': {
            'codigo': 'SP123456789BR',
            'status': 'Em trânsito',
            'loja': 'Shopee',
            'transportadora': 'Correios',
            'historico': [
                {
                    'status': 'Objeto entregue ao destinatário',
                    'descricao': 'Objeto entregue ao destinatário',
                    'local': 'São Paulo - SP',
                    'data': '15/01/2025 14:30'
                },
                {
                    'status': 'Objeto saiu para entrega',
                    'descricao': 'Objeto saiu para entrega com o carteiro',
                    'local': 'São Paulo - SP',
                    'data': '15/01/2025 08:00'
                },
                {
                    'status': 'Objeto arrivedo na unidade de distribuição',
                    'descricao': 'Objeto arrivedo na Unidade de Distribuição - São Paulo/SP',
                    'local': 'São Paulo - SP',
                    'data': '14/01/2025 22:15'
                },
                {
                    'status': 'Objeto postado',
                    'descricao': 'Objeto postado na agência dos Correios',
                    'local': 'Rio de Janeiro - RJ',
                    'data': '12/01/2025 16:45'
                }
            ]
        },
        'JO987654321BR': {
            'codigo': 'JO987654321BR',
            'status': 'Em trânsito',
            'loja': 'Shopee',
            'transportadora': 'J&T Express',
            'historico': [
                {
                    'status': 'Em trânsito para entrega',
                    'descricao': 'Objeto em trânsito para a cidade de destino',
                    'local': 'Belo Horizonte - MG',
                    'data': '16/01/2025 11:20'
                },
                {
                    'status': 'Objeto na unidade de distribuição',
                    'descricao': 'Objeto arrivedo na unidade de distribuição',
                    'local': 'Belo Horizonte - MG',
                    'data': '15/01/2025 19:30'
                },
                {
                    'status': 'Objeto coletado',
                    'descricao': 'Objeto coletado pela transportadora',
                    'local': 'São Paulo - SP',
                    'data': '14/01/2025 10:00'
                }
            ]
        },
        #exemplo correios
        'AB123456789BR': {
            'codigo': 'AB123456789BR',
            'status': 'Entregue',
            'loja': 'Magazine Luiza',
            'transportadora': 'Correios',
            'historico': [
                {
                    'status': 'Entregue',
                    'descricao': 'Objeto entregue ao destinatário',
                    'local': 'Brasília - DF',
                    'data': '10/01/2025 09:15'
                },
                {
                    'status': 'Saiu para entrega',
                    'descricao': 'Objeto saiu para entrega',
                    'local': 'Brasília - DF',
                    'data': '10/01/2025 07:30'
                },
                {
                    'status': 'Na agência',
                    'descricao': 'Objeto arrivedo na agência',
                    'local': 'Brasília - DF',
                    'data': '09/01/2025 16:45'
                },
                {
                    'status': 'Postado',
                    'descricao': 'Objeto postado',
                    'local': 'São Paulo - SP',
                    'data': '07/01/2025 14:20'
                }
            ]
        },
        #outros exemplos
        'AA123456783AZ': {
            'codigo': 'AA123456783AZ',
            'status': 'Em trânsito',
            'loja': 'Amazon',
            'transportadora': 'Azul Cargo',
            'historico': [
                {
                    'status': 'Em trânsito',
                    'descricao': 'Objeto em trânsito',
                    'local': 'Recife - PE',
                    'data': '16/01/2025 08:00'
                },
                {
                    'status': 'Processando',
                    'descricao': 'Objeto em processamento',
                    'local': 'Salvador - BA',
                    'data': '15/01/2025 18:30'
                },
                {
                    'status': 'Postado',
                    'descricao': 'Objeto postado',
                    'local': 'São Paulo - SP',
                    'data': '14/01/2025 12:00'
                }
            ]
        },
        'JD987654321BR': {
            'codigo': 'JD987654321BR',
            'status': 'Em trânsito',
            'loja': 'Mercado Livre',
            'transportadora': 'JadLog',
            'historico': [
                {
                    'status': 'Saiu para entrega',
                    'descricao': 'Objeto saiu para entrega',
                    'local': 'Curitiba - PR',
                    'data': '16/01/2025 06:00'
                },
                {
                    'status': 'Chegou na cidade',
                    'descricao': 'Objeto chegou na cidade de destino',
                    'local': 'Curitiba - PR',
                    'data': '15/01/2025 22:00'
                },
                {
                    'status': 'Em transferência',
                    'descricao': 'Objeto em transferência',
                    'local': 'São Paulo - SP',
                    'data': '14/01/2025 14:00'
                }
            ]
        }
    }
    
    @staticmethod
    def verificar_demo(codigo):
        """
        Verifica se o código é um código de demonstração
        
        Args:
            codigo: Código de rastreamento
            
        Returns:
            dict: Dados do rastreamento demo ou None
        """
        codigo = codigo.strip().upper()
        
        # Verificar se existe nos demos
        if codigo in ModoDemo.PEDIDOS_DEMO:
            return ModoDemo.PEDIDOS_DEMO[codigo]
        
        # Verificar prefixos comuns
        prefixos = {
            'SP': 'Shopee',
            'JO': 'Shopee', 
            'JP': 'Shopee',
            'AB': 'Correios',
            'AA': 'Azul',
            'JD': 'JadLog'
        }
        
        for prefixo, loja in prefixos.items():
            if codigo.startswith(prefixo):
                # Retornar um formato genérico baseado no prefixo
                return {
                    'codigo': codigo,
                    'status': 'Em trânsito',
                    'loja': loja,
                    'transportadora': 'Correios',
                    'historico': [
                        {
                            'status': 'Objeto postado',
                            'descricao': f'Objeto foi postado na {loja}',
                            'local': 'Brasil',
                            'data': 'Demo - Data não disponível'
                        }
                    ],
                    'demo': True
                }
        
        return None
    
    @staticmethod
    def listar_codigos_demo():
        """Retorna lista de códigos de demonstração disponíveis"""
        return list(ModoDemo.PEDIDOS_DEMO.keys())


# Função de convenience para testar
def testar_rastreamento():
    """Testa o sistema de demonstração"""
    print("=" * 60)
    print("🧪 TESTE DO MODO DEMONSTRAÇÃO")
    print("=" * 60)
    
    codigos_teste = [
        'SP123456789BR',   # Shopee
        'JO987654321BR',   # Shopee J&T
        'AB123456789BR',   # Correios Magazine Luiza
        'AA123456783AZ',   # Azul Amazon
        'JD987654321BR'    # JadLog Mercado Livre
    ]
    
    print("\n📋 Códigos de demonstração disponíveis:")
    for codigo in codigos_teste:
        demo = ModoDemo.verificar_demo(codigo)
        if demo:
            print(f"\n  📦 {codigo}")
            print(f"     Loja: {demo['loja']}")
            print(f"     Status: {demo['status']}")
            print(f"     Transportadora: {demo['transportadora']}")
    
    print("\n" + "=" * 60)
    print("Para testar, digite um dos códigos acima no sistema!")
    print("=" * 60)


if __name__ == '__main__':
    testar_rastreamento()

