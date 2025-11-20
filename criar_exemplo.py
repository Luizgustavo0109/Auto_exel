import openpyxl

# Criar um arquivo de exemplo para testar o script
wb = openpyxl.Workbook()
ws = wb.active

# Adicionar cabeçalhos
cabecalhos = ['Categoria', 'Produto', 'Quantidade', 'Preço']
for col, cabecalho in enumerate(cabecalhos, 1):
    ws.cell(row=1, column=col, value=cabecalho)

# Adicionar dados de exemplo
dados = [
    ('Eletrônicos', 'Smartphone', 5, 1200.00),
    ('Eletrônicos', 'Notebook', 3, 3500.00),
    ('Eletrônicos', 'Tablet', 7, 800.00),
    ('Vestuário', 'Camiseta', 20, 49.90),
    ('Vestuário', 'Calça Jeans', 15, 89.90),
    ('Vestuário', 'Tênis', 10, 199.90),
    ('Alimentos', 'Arroz 5kg', 30, 22.50),
    ('Alimentos', 'Feijão 1kg', 40, 8.75),
    ('Alimentos', 'Óleo de Soja', 25, 7.99)
]

for i, (categoria, produto, quantidade, preco) in enumerate(dados, 2):
    ws.cell(row=i, column=1, value=categoria)
    ws.cell(row=i, column=2, value=produto)
    ws.cell(row=i, column=3, value=quantidade)
    ws.cell(row=i, column=4, value=preco)

# Salvar o arquivo
wb.save('entrada.xlsx')
print("Arquivo de exemplo 'entrada.xlsx' criado com sucesso!")