import requests
import json

class RastreamentoUnificado:
    """
    Sistema de rastreamento unificado que tenta múltiplas APIs
    para garantir maior chance de sucesso
    """
    
    # URLs de diferentes serviços de rastreamento
    SERVICOS = [
        # Postmon (lento mas funciona)
        {
            'nome': 'Postmon',
            'url': 'https://api2.postmon.com.br/v1/rastreio/ect/',
            'timeout': 15
        },
        # Rastreamento Correios oficial
        {
            'nome': 'Correios',
            'url': 'https://rastreamento.correios.com.br/api/v1/sro/',
            'timeout': 15
        },
        # Alternative - packages
        {
            'nome': 'AnyPackage',
            'url': 'https://api.anypackage.com.br/v1/rastreamento/',
            'timeout': 10
        }
    ]
    
    @staticmethod
    def rastrear(codigo):
        """
        Tenta rastrear em múltiplos serviços
        
        Args:
            codigo: Código de rastreamento
        
        Returns:
            dict: Resultado do rastreamento ou None
        """
        codigo = codigo.strip().upper()
        
        print(f"🔍 Tentando rastrear: {codigo}")
        
        # Tentar cada serviço
        for servico in RastreamentoUnificado.SERVICOS:
            try:
                print(f"  ▶️  Tentando {servico['nome']}...")
                url = f"{servico['url']}{codigo}"
                response = requests.get(url, timeout=servico['timeout'])
                
                if response.status_code == 200:
                    data = response.json()
                    resultado = RastreamentoUnificado._processar_resposta(data, servico['nome'])
                    
                    if resultado and resultado.get('historico'):
                        print(f"  ✅ Sucesso com {servico['nome']}!")
                        return resultado
                        
            except requests.exceptions.Timeout:
                print(f"  ⏱️  {servico['nome']} timeout")
            except requests.exceptions.ConnectionError:
                print(f"  ❌ {servico['nome']} conexão falhou")
            except Exception as e:
                print(f"  ❌ {servico['nome']} erro: {e}")
        
        # Se nenhum serviço funcionou, retornar erro detalhado
        return {
            'erro': 'Código não encontrado em nenhum serviço de rastreamento',
            'codigo': codigo,
            'sugestoes': [
                'Verifique se o código está correto',
                'O código pode levar 24-48h para ser ativado após a compra',
                'O código pode ter sido digitado incorretamente'
            ]
        }
    
    @staticmethod
    def _processar_resposta(data, servico_nome):
        """Processa resposta de diferentes formatos de API"""
        
        # Formato Postmon
        if 'eventos' in data:
            eventos = []
            for evento in data.get('eventos', []):
                eventos.append({
                    'status': evento.get('status', 'Em Trânsito'),
                    'descricao': evento.get('descricao', ''),
                    'local': evento.get('unidade', {}).get('nome', '') or evento.get('local', ''),
                    'data': evento.get('data', '') + ' ' + evento.get('hora', '')
                })
            
            return {
                'codigo': data.get('codigo', ''),
                'status': eventos[0]['status'] if eventos else 'Em Trânsito',
                'historico': eventos,
                'servico': servico_nome
            }
        
        # Formato Correios oficial
        if 'objeto' in data:
            objeto = data.get('objeto', {})
            eventos = []
            
            if 'evento' in objeto:
                for evento in objeto.get('evento', []):
                    eventos.append({
                        'status': evento.get('descricao', '').split(' - ')[0] if evento.get('descricao') else 'Em Trânsito',
                        'descricao': evento.get('descricao', ''),
                        'local': f"{evento.get('cidade', '')} - {evento.get('uf', '')}",
                        'data': evento.get('dataHora', '')
                    })
            
            return {
                'codigo': objeto.get('numero', ''),
                'status': eventos[0]['status'] if eventos else 'Em Trânsito',
                'historico': eventos,
                'servico': servico_nome
            }
        
        # Outro formato
        return {
            'codigo': data.get('codigo', data.get('tracking_code', '')),
            'status': data.get('status', 'Em Trânsito'),
            'historico': data.get('events', data.get('historico', [])),
            'servico': servico_nome
        }


# Função de conveniência para usar no Flask
def rastrear_pedido_unificado(codigo):
    """Rastreia pedido usando múltiplos serviços"""
    return RastreamentoUnificado.rastrear(codigo)


if __name__ == '__main__':
    # Teste interativo
    print("=" * 50)
    print("🔍 TESTE DE RASTREAMENTO UNIFICADO")
    print("=" * 50)
    
    codigo = input("Digite o código de rastreamento: ").strip()
    
    if codigo:
        resultado = rastrear_pedido_unificado(codigo)
        
        if 'erro' not in resultado:
            print("\n✅ Resultado:")
            print(f"📦 Código: {resultado.get('codigo', codigo)}")
            print(f"📍 Status: {resultado.get('status', 'Em Trânsito')}")
            print(f"🔗 Serviço: {resultado.get('servico', 'N/A')}")
            
            print("\n📜 Histórico:")
            for i, evento in enumerate(resultado.get('historico', [])[:5], 1):
                print(f"\n{i}. {evento.get('status', '')}")
                print(f"   {evento.get('descricao', '')}")
                print(f"   📍 {evento.get('local', '')}")
                print(f"   🕐 {evento.get('data', '')}")
        else:
            print(f"\n❌ {resultado.get('erro')}")
            if 'sugestoes' in resultado:
                print("\n💡 Sugestões:")
                for s in resultado['sugestoes']:
                    print(f"   - {s}")

