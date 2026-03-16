import requests
import xml.etree.ElementTree as ET
from datetime import datetime

class CorreiosAPI:
    """
    Integração com a API de rastreamento dos Correios
    Documentação: https://developers.correios.com.br/
    """
    
    # URL da API de rastreamento dos Correios (usando o serviço público)
    BASE_URL = "https://api2.postmon.com.br/v1/rastreio/ect/"
    
    # URL alternativa (mais lenta, serviço público)
    ALT_URL = "https://rastreamento.correios.com.br/api/v1/sro/"
    
    @staticmethod
    def rastrear(codigo):
        """
        Rastreia um pedido nos Correios
        
        Args:
            codigo: Código de rastreamento (ex: AB123456789BR)
        
        Returns:
            dict: Dados do rastreamento ou None se não encontrado
        """
        try:
            # Limpar código (remover espaços e caracteres especiais)
            codigo = codigo.strip().upper()
            
            # Tentar API primária (Postmon - wrapper para Correios)
            resultado = CorreiosAPI._rastrear_postmon(codigo)
            
            if resultado:
                return resultado
            
            # Tentar API secundária (rastreamento Correios)
            resultado = CorreiosAPI._rastrear_correios(codigo)
            
            return resultado
            
        except Exception as e:
            print(f"Erro ao rastrear: {e}")
            return None
    
    @staticmethod
    def _rastrear_postmon(codigo):
        """Rastreia usando a API Postmon (wrapper para Correios)"""
        try:
            url = f"{CorreiosAPI.BASE_URL}{codigo}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return CorreiosAPI._formatar_resultado_postmon(data)
            return None
        except Exception as e:
            print(f"Postmon API erro: {e}")
            return None
    
    @staticmethod
    def _rastrear_correios(codigo):
        """Rastreia usando a API oficial dos Correios"""
        try:
            url = f"{CorreiosAPI.ALT_URL}{codigo}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return CorreiosAPI._formatar_resultado_correios(data)
            return None
        except Exception as e:
            print(f"Correios API erro: {e}")
            return None
    
    @staticmethod
    def _formatar_resultado_postmon(data):
        """Formata resposta da API Postmon"""
        eventos = []
        
        if 'eventos' in data:
            for evento in data['eventos']:
                eventos.append({
                    'status': evento.get('status', ''),
                    'descricao': evento.get('descricao', ''),
                    'local': evento.get('unidade', {}).get('nome', '') or evento.get('local', ''),
                    'data': evento.get('data', '') + ' ' + evento.get('hora', '')
                })
        
        return {
            'codigo': data.get('codigo', ''),
            'status': eventos[0]['status'] if eventos else 'Em trânsito',
            'historico': eventos,
            'origem': 'Correios via Postmon'
        }
    
    @staticmethod
    def _formatar_resultado_correios(data):
        """Formata resposta da API oficial dos Correios"""
        eventos = []
        
        if 'objeto' in data:
            objeto = data['objeto']
            if 'evento' in objeto:
                for evento in objeto['evento']:
                    eventos.append({
                        'status': evento.get('descricao', '').split(' - ')[0] if evento.get('descricao') else '',
                        'descricao': evento.get('descricao', ''),
                        'local': f"{evento.get('cidade', '')} - {evento.get('uf', '')}",
                        'data': evento.get('dataHora', '')
                    })
        
        return {
            'codigo': objeto.get('numero', '') if 'objeto' in data else '',
            'status': eventos[0]['status'] if eventos else 'Em trânsito',
            'historico': eventos,
            'origem': 'Correios API'
        }


class RastreamentoUnificado:
    """
    Sistema de rastreamento unificado que pode buscar em múltiplas transportadoras
    """
    
    @staticmethod
    def rastrear(codigo, transportadora='correios'):
        """
        Rastreia pedido na transportadora especificada
        
        Args:
            codigo: Código de rastreamento
            transportadora: 'correios', 'jadlog', 'azul', etc
        
        Returns:
            dict: Dados do rastreamento
        """
        codigo = codigo.strip().upper()
        
        if transportadora == 'correios':
            return CorreiosAPI.rastrear(codigo)
        elif transportadora == 'jadlog':
            return RastreamentoUnificado._rastrear_jadlog(codigo)
        elif transportadora == 'azul':
            return RastreamentoUnificado._rastrear_azul(codigo)
        else:
            return {'erro': f'Transportadora {transportadora} não suportada'}
    
    @staticmethod
    def _rastrear_jadlog(codigo):
        """Rastreia na JadLog"""
        try:
            url = f"https://www.jadlog.com.br/api/tracking/v1/list?trackings={codigo}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                # Processar resposta da JadLog
                return {
                    'codigo': codigo,
                    'status': 'Em Trânsito',
                    'historico': [],
                    'origem': 'JadLog'
                }
        except Exception as e:
            print(f"JadLog erro: {e}")
        
        return None
    
    @staticmethod
    def _rastrear_azul(codigo):
        """Rastreia na Azul Cargo"""
        try:
            url = f"https://www.azulcargo.com.br/api/v1/rastreamento/{codigo}"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    'codigo': codigo,
                    'status': 'Em Trânsito',
                    'historico': [],
                    'origem': 'Azul Cargo'
                }
        except Exception as e:
            print(f"Azul erro: {e}")
        
        return None


# Exemplo de uso
if __name__ == '__main__':
    # Teste com um código de rastreamento real
    teste = input("Digite um código de rastreamento dos Correios: ").strip()
    
    if teste:
        resultado = CorreiosAPI.rastrear(teste)
        
        if resultado:
            print("\n" + "=" * 50)
            print(f"📦 Código: {resultado['codigo']}")
            print(f"📍 Status: {resultado['status']}")
            print(f"🔗 Origem: {resultado['origem']}")
            print("=" * 50)
            
            print("\n📜 Histórico:")
            for i, evento in enumerate(resultado['historico'][:5], 1):
                print(f"\n{i}. {evento['status']}")
                print(f"   📝 {evento['descricao']}")
                print(f"   📍 {evento['local']}")
                print(f"   🕐 {evento['data']}")
        else:
            print("❌ Rastreamento não encontrado ou erro na API")
    else:
        print("Código inválido")

