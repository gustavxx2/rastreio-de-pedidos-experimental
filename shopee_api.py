import requests
import json

class ShopeeAPI:
    """
    Integração com API de rastreamento da Shopee
    A Shopee usa principalmente Correios e transporters próprias
    """
    
    # APIs públicas para rastreamento
    CORREIOS_URL = "https://api2.postmon.com.br/v1/rastreio/ect/"
    RASTREAMENTO_CORREIOS = "https://rastreamento.correios.com.br/api/v1/sro/"
    
    @staticmethod
    def rastrear(codigo):
        """
        Rastreia pedido da Shopee
        
        Args:
            codigo: Código de rastreamento da Shopee
        
        Returns:
            dict: Dados do rastreamento
        """
        try:
            # Limpar código
            codigo = codigo.strip().upper()
            
            # Tentar diferentes APIs de rastreamento
            resultado = ShopeeAPI._rastrear_correios(codigo)
            
            if resultado and resultado.get('historico'):
                resultado['origem'] = 'Shopee (via Correios)'
                resultado['loja'] = 'Shopee'
                return resultado
            
            # Tentar API alternativa
            resultado = ShopeeAPI._rastrear_alternativo(codigo)
            
            if resultado:
                resultado['origem'] = 'Shopee'
                resultado['loja'] = 'Shopee'
                return resultado
            
            return None
            
        except Exception as e:
            print(f"Erro ao rastrear Shopee: {e}")
            return None
    
    @staticmethod
    def _rastrear_correios(codigo):
        """Rastreia usando API dos Correios"""
        try:
            url = f"{ShopeeAPI.CORREIOS_URL}{codigo}"
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                return ShopeeAPI._formatar_resposta(data)
            return None
        except Exception as e:
            print(f"Erro Postmon: {e}")
            return None
    
    @staticmethod
    def _rastrear_alternativo(codigo):
        """Método alternativo de rastreamento"""
        try:
            url = f"{ShopeeAPI.RASTREAMENTO_CORREIOS}{codigo}"
            response = requests.get(url, timeout=15)
            
            if response.status_code == 200:
                data = response.json()
                return ShopeeAPI._formatar_correios_oficial(data)
            return None
        except Exception as e:
            print(f"Erro Correios: {e}")
            return None
    
    @staticmethod
    def _formatar_resposta(data):
        """Formata resposta da API Postmon"""
        eventos = []
        
        if 'eventos' in data:
            for evento in data['eventos']:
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
            'loja': 'Shopee',
            'transportadora': 'Correios'
        }
    
    @staticmethod
    def _formatar_correios_oficial(data):
        """Formata resposta da API oficial dos Correios"""
        eventos = []
        
        try:
            if 'objeto' in data:
                objeto = data['objeto']
                if 'evento' in objeto:
                    for evento in objeto['evento']:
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
                    'loja': 'Shopee',
                    'transportadora': 'Correios'
                }
        except:
            pass
        
        return None


class RastreamentoLojas:
    """
    Sistema unificado de rastreamento para múltiplas lojas
    """
    
    # Mapeamento de prefixos de código para lojas
    PREFIXOS = {
        'JO': 'Shopee',      # Shopee J&T
        'JP': 'Shopee',      # Shopee J&T
        'SP': 'Shopee',      # Shopee
        'CORREIOS': 'Correios',
        'AA': 'Azul',        # Azul Cargo
        'JD': 'JadLog',      # JadLog
    }
    
    @staticmethod
    def detectar_loja(codigo):
        """Detecta qual loja/transportadora pelo código"""
        codigo = codigo.strip().upper()
        
        for prefixo, loja in RastreamentoLojas.PREFIXOS.items():
            if codigo.startswith(prefixo):
                return loja
        
        return 'Desconhecido'
    
    @staticmethod
    def rastrear(codigo, loja=None):
        """
        Rastreia usando a API correta para cada loja
        
        Args:
            codigo: Código de rastreamento
            loja: Nome da loja (opcional, se não especificado detecta automaticamente)
        
        Returns:
            dict: Dados do rastreamento
        """
        codigo = codigo.strip().upper()
        
        # Detectar loja automaticamente se não especificada
        if not loja:
            loja = RastreamentoLojas.detectar_loja(codigo)
        
        # Rastrear conforme a loja
        if loja == 'Shopee':
            return ShopeeAPI.rastrear(codigo)
        elif loja == 'Correios':
            from correios_api import CorreiosAPI
            return CorreiosAPI.rastrear(codigo)
        else:
            # Tentar rastreamento geral
            from correios_api import CorreiosAPI
            resultado = CorreiosAPI.rastrear(codigo)
            if resultado:
                resultado['loja'] = loja
            return resultado


# Exemplo de uso
if __name__ == '__main__':
    print("=" * 50)
    print("🛒 TESTE DE RASTREAMENTO SHOPEE")
    print("=" * 50)
    
    # Testar com código da Shopee
    teste = input("Digite o código de rastreamento da Shopee: ").strip()
    
    if teste:
        resultado = ShopeeAPI.rastrear(teste)
        
        if resultado:
            print("\n✅ Resultado:")
            print(f"📦 Código: {resultado.get('codigo', teste)}")
            print(f"🏪 Loja: {resultado.get('loja', 'Shopee')}")
            print(f"🚚 Transportadora: {resultado.get('transportadora', 'N/A')}")
            print(f"📍 Status: {resultado.get('status', 'Em Trânsito')}")
            
            print("\n📜 Histórico:")
            for i, evento in enumerate(resultado.get('historico', [])[:5], 1):
                print(f"\n{i}. {evento.get('status', '')}")
                print(f"   {evento.get('descricao', '')}")
                print(f"   📍 {evento.get('local', '')}")
                print(f"   🕐 {evento.get('data', '')}")
        else:
            print("\n❌ Rastreamento não encontrado.")
            print("Dicas:")
            print("- Verifique se o código está correto")
            print("- O código pode levar 24-48h para ativarse no sistema dos Correios")
            print("- Codes Shopee geralmente começam com 'SP', 'JO', 'JP'")

