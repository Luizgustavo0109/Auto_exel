# Processador de Planilhas Excel

Sistema web Django para processamento de planilhas Excel, gerando resumos por categoria com cálculos automáticos.

## Funcionalidades

- Upload de arquivos Excel (.xlsx, .xls)
- Validação robusta de arquivos e dados
- Processamento automático com resumo por categoria
- Download do arquivo processado
- Interface moderna e responsiva
- Sistema de logging completo
- Proteção CSRF e configurações de segurança

## Requisitos

- Python 3.8+
- Django 4.2.7
- openpyxl 3.1.2
- python-dotenv 1.0.0

## Instalação

1. Clone o repositório:
```bash
git clone <url-do-repositorio>
cd planilhas
```

2. Crie um ambiente virtual:
```bash
python -m venv env
```

3. Ative o ambiente virtual:
```bash
# Windows
.\env\Scripts\activate

# Linux/Mac
source env/bin/activate
```

4. Instale as dependências:
```bash
pip install -r requirements.txt
```

5. Configure as variáveis de ambiente:
```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite o arquivo .env com suas configurações
```

6. Execute as migrações:
```bash
python manage.py migrate
```

7. Inicie o servidor de desenvolvimento:
```bash
python manage.py runserver
```

## Scripts Utilitários

Este projeto inclui scripts auxiliares em `scripts/`:

- `scripts/processador_planilha.py`: Executa o processamento de uma planilha Excel pela linha de comando.

Para usar:
```bash
python scripts/processador_planilha.py
```
Certifique-se de instalar as dependências (`openpyxl`) e usar um arquivo de entrada válido.

## Formato da Planilha

A planilha Excel deve conter as seguintes colunas obrigatórias:

- **Categoria**: Nome da categoria do produto
- **Produto**: Nome do produto
- **Quantidade**: Quantidade numérica
- **Preço**: Preço unitário (numérico)

### Exemplo:
| Categoria | Produto | Quantidade | Preço |
|-----------|---------|------------|-------|
| Eletrônicos | Smartphone | 10 | 800.00 |
| Roupas | Camiseta | 25 | 50.00 |

## Configuração para Produção

### Variáveis de Ambiente

Configure as seguintes variáveis no arquivo `.env`:

```env
SECRET_KEY=sua-chave-secreta-aqui
DEBUG=False
ALLOWED_HOSTS=seu-dominio.com,www.seu-dominio.com
MAX_UPLOAD_SIZE=10485760
ALLOWED_FILE_EXTENSIONS=.xlsx,.xls
```

### Configurações de Segurança

O projeto inclui configurações de segurança que são ativadas automaticamente quando `DEBUG=False`:

- Proteção XSS
- Proteção contra Clickjacking
- HSTS (HTTP Strict Transport Security)
- Cookies seguros
- Proteção CSRF

### Servidor de Produção

Para produção, use um servidor WSGI como Gunicorn:

```bash
pip install gunicorn
gunicorn saas_site.wsgi:application
```

### Arquivos Estáticos

Para servir arquivos estáticos em produção:

```bash
python manage.py collectstatic
```

## Logs

O sistema gera logs em:
- Console (desenvolvimento)
- Arquivo `logs/django.log` (produção)

Níveis de log configurados:
- INFO: Operações normais
- WARNING: Situações de atenção
- ERROR: Erros de processamento
- DEBUG: Informações detalhadas (apenas em desenvolvimento)

## Estrutura do Projeto

```
saas_site/
├── saas_site/          # Projeto Django (settings, urls, wsgi)
├── planilhas/          # App principal
├── templates/          # Templates HTML
├── scripts/            # Scripts utilitários (CLI)
├── logs/               # Arquivos de log
├── staticfiles/        # Arquivos estáticos coletados
├── .env                # Variáveis de ambiente
├── .env.example        # Exemplo de configuração
├── requirements.txt    # Dependências
└── manage.py           # Script de gerenciamento Django
```

## Validações Implementadas

### Arquivo
- Tamanho máximo: 10MB (configurável)
- Extensões permitidas: .xlsx, .xls
- Nome do arquivo: máximo 255 caracteres

### Dados
- Verificação de colunas obrigatórias
- Validação de tipos de dados numéricos
- Verificação de dados além do cabeçalho

### Segurança
- Proteção CSRF em formulários
- Validação de entrada
- Sanitização de dados
- Logs de segurança

## Tratamento de Erros

O sistema trata os seguintes tipos de erro:

- Arquivo não selecionado
- Formato de arquivo inválido
- Arquivo corrompido ou ilegível
- Colunas obrigatórias ausentes
- Dados inválidos ou inconsistentes
- Erros de processamento

## Suporte

Para problemas ou dúvidas:
1. Verifique os logs em `logs/django.log`
2. Confirme se todas as dependências estão instaladas
3. Verifique se o formato da planilha está correto
4. Consulte a documentação do Django para configurações avançadas

## Licença

Este projeto está sob licença MIT. Veja o arquivo LICENSE para mais detalhes.