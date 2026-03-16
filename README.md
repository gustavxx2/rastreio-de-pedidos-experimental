# 🚀 Rastreio Express - Sistema de Rastreamento de Pedidos

Um sistema completo de rastreamento de pedidos para lojas online, desenvolvido em Python (Flask) com banco de dados SQLite.

## 📋 Funcionalidades

- 🌐 **Frontend moderno** - Interface responsiva e intuitiva
- 📦 **Rastreamento em tempo real** - Acompanhe o status do pedido
- 🔄 **API RESTful** - Integração com outras aplicações
- 💾 **Banco de dados SQLite** - Sem necessidade de instalação
- 🔒 **Validação de dados** - Verificação de emails e dados

## 🛠️ Tecnologias

- **Backend**: Python 3 + Flask
- **Banco de Dados**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript

## 📁 Estrutura do Projeto

```
rastreio_pedidos/
├── app.py                  # Aplicação principal (servidor web)
├── api.py                  # Endpoints da API
├── database.py             # Configuração do banco de dados
├── models.py               # Modelos de dados
├── criar_dados_exemplo.py  # Script para criar pedidos de teste
├── requirements.txt        # Dependências Python
├── templates/
│   └── index.html          # Interface do usuário
└── static/
    └── (arquivos estáticos)
```

## 🚦 Como Executar

### 1. Instalação das Dependências

```bash
pip install -r requirements.txt
```

### 2. Criar Dados de Exemplo (Opcional)

```bash
python criar_dados_exemplo.py
```

Isso criará 3 pedidos de exemplo para você testar.

### 3. Iniciar o Servidor

```bash
python app.py
```

### 4. Acessar o Sistema

Abra seu navegador e akses: **http://localhost:5000**

## 📦 Códigos para Testar

Após executar o script de dados de exemplo, você poderá testar com:

- `RA123456789BR` - Pedido entregue
- `RA987654321BR` - Pedido em trânsito
- `RA456789123BR` - Pedido em processamento

## 🔌 API Endpoints

| Método | Endpoint                          | Descrição                  |
| ------ | --------------------------------- | -------------------------- |
| GET    | `/api/rastrear/<codigo>`          | Rastrear pedido por código |
| GET    | `/api/pedidos`                    | Listar todos os pedidos    |
| POST   | `/api/pedidos`                    | Criar novo pedido          |
| PUT    | `/api/pedidos/<codigo>/atualizar` | Atualizar status           |
| GET    | `/api/lojas`                      | Listar lojas cadastradas   |

### Exemplos de uso da API

**Rastrear pedido:**

```bash
curl http://localhost:5000/api/rastrear/RA123456789BR
```

**Criar pedido:**

```bash
curl -X POST http://localhost:5000/api/pedidos \
  -H "Content-Type: application/json" \
  -d '{
    "codigo_rastreio": "RA111222333BR",
    "cliente_nome": "João",
    "cliente_email": "joao@email.com",
    "produto": "Produto Teste",
    "valor": 99.90,
    "loja": "Minha Loja"
  }'
```

**Atualizar status:**

```bash
curl -X PUT http://localhost:5000/api/pedidos/RA111222333BR/atualizar \
  -H "Content-Type: application/json" \
  -d '{
    "status": "Enviado",
    "descricao": "Pedido enviado",
    "local": "São Paulo - SP"
  }'
```

## 🎨 Screenshots

O sistema inclui:

- Busca por código de rastreamento
- Timeline de histórico de atualizações
- Design responsivo (funciona em celular)
- Feedback visual para erros e carregamento

## 📝 Licença

Este projeto é apenas para fins educacionais e demonstrativos.
