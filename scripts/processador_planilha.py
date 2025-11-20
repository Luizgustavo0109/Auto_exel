import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
from collections import defaultdict

def processar_planilha():
    # Abrir o arquivo de entrada
    try:
        wb_entrada = openpyxl.load_workbook('entrada.xlsx')
        planilha_entrada = wb_entrada.active
    except FileNotFoundError:
        print("Erro: O arquivo 'entrada.xlsx' não foi encontrado.")
        return
    except Exception as e:
        print(f"Erro ao abrir o arquivo de entrada: {e}")
        return
    
    # Verificar se a planilha tem dados
    if planilha_entrada.max_row <= 1:
        print("Erro: A planilha de entrada não contém dados além do cabeçalho.")
        return
    
    # Obter os cabeçalhos
    cabecalhos = [planilha_entrada.cell(row=1, column=i).value for i in range(1, planilha_entrada.max_column + 1)]
    
    # Verificar se as colunas necessárias existem
    colunas_necessarias = ['Categoria', 'Produto', 'Quantidade', 'Preço']
    indices_colunas = {}
    
    for coluna in colunas_necessarias:
        if coluna in cabecalhos:
            indices_colunas[coluna] = cabecalhos.index(coluna) + 1
        else:
            print(f"Erro: A coluna '{coluna}' não foi encontrada na planilha de entrada.")
            return
    
    # Processar os dados
    dados_por_categoria = defaultdict(list)
    
    for row in range(2, planilha_entrada.max_row + 1):
        categoria = planilha_entrada.cell(row=row, column=indices_colunas['Categoria']).value
        produto = planilha_entrada.cell(row=row, column=indices_colunas['Produto']).value
        
        try:
            quantidade = float(planilha_entrada.cell(row=row, column=indices_colunas['Quantidade']).value or 0)
            preco = float(planilha_entrada.cell(row=row, column=indices_colunas['Preço']).value or 0)
            subtotal = quantidade * preco
        except (ValueError, TypeError):
            print(f"Aviso: Dados inválidos na linha {row}. Usando 0 como valor padrão.")
            quantidade = 0
            preco = 0
            subtotal = 0
        
        dados_por_categoria[categoria].append({
            'Produto': produto,
            'Quantidade': quantidade,
            'Preço': preco,
            'Subtotal': subtotal
        })
    
    # Calcular subtotais por categoria
    subtotais_categoria = {}
    total_geral = 0
    
    for categoria, produtos in dados_por_categoria.items():
        subtotal_categoria = sum(produto['Subtotal'] for produto in produtos)
        subtotais_categoria[categoria] = subtotal_categoria
        total_geral += subtotal_categoria
    
    # Criar a planilha de saída
    wb_saida = openpyxl.Workbook()
    planilha_saida = wb_saida.active
    planilha_saida.title = "Resumo por Categoria"
    
    # Definir estilos
    estilo_cabecalho = Font(bold=True)
    estilo_subtotal = Font(bold=True)
    fundo_subtotal = PatternFill(start_color="FFFF00", end_color="FFFF00", fill_type="solid")
    estilo_total = Font(bold=True)
    fundo_total = PatternFill(start_color="92D050", end_color="92D050", fill_type="solid")
    
    # Adicionar cabeçalhos
    cabecalhos_saida = ['Categoria', 'Produto', 'Quantidade', 'Preço', 'Subtotal']
    for col, cabecalho in enumerate(cabecalhos_saida, 1):
        celula = planilha_saida.cell(row=1, column=col, value=cabecalho)
        celula.font = estilo_cabecalho
    
    # Adicionar dados
    linha_atual = 2
    
    for categoria, produtos in dados_por_categoria.items():
        primeira_linha_categoria = linha_atual
        
        for produto in produtos:
            planilha_saida.cell(row=linha_atual, column=1, value=categoria)
            planilha_saida.cell(row=linha_atual, column=2, value=produto['Produto'])
            planilha_saida.cell(row=linha_atual, column=3, value=produto['Quantidade'])
            
            celula_preco = planilha_saida.cell(row=linha_atual, column=4, value=produto['Preço'])
            celula_preco.number_format = '#,##0.00'
            
            celula_subtotal = planilha_saida.cell(row=linha_atual, column=5, value=produto['Subtotal'])
            celula_subtotal.number_format = '#,##0.00'
            
            linha_atual += 1
        
        # Adicionar linha de subtotal para a categoria
        planilha_saida.cell(row=linha_atual, column=1, value=f"Subtotal - {categoria}")
        planilha_saida.merge_cells(start_row=linha_atual, start_column=1, end_row=linha_atual, end_column=4)
        
        for col in range(1, 5):
            celula = planilha_saida.cell(row=linha_atual, column=col)
            celula.font = estilo_subtotal
            celula.fill = fundo_subtotal
        
        celula_subtotal_categoria = planilha_saida.cell(row=linha_atual, column=5, value=subtotais_categoria[categoria])
        celula_subtotal_categoria.font = estilo_subtotal
        celula_subtotal_categoria.fill = fundo_subtotal
        celula_subtotal_categoria.number_format = '#,##0.00'
        
        linha_atual += 1
    
    # Adicionar linha de total geral
    planilha_saida.cell(row=linha_atual, column=1, value="TOTAL GERAL")
    planilha_saida.merge_cells(start_row=linha_atual, start_column=1, end_row=linha_atual, end_column=4)
    
    for col in range(1, 5):
        celula = planilha_saida.cell(row=linha_atual, column=col)
        celula.font = estilo_total
        celula.fill = fundo_total
    
    celula_total_geral = planilha_saida.cell(row=linha_atual, column=5, value=total_geral)
    celula_total_geral.font = estilo_total
    celula_total_geral.fill = fundo_total
    celula_total_geral.number_format = '#,##0.00'
    
    # Ajustar largura das colunas
    for col in range(1, len(cabecalhos_saida) + 1):
        planilha_saida.column_dimensions[get_column_letter(col)].auto_size = True
    
    # Centralizar cabeçalhos
    for col in range(1, len(cabecalhos_saida) + 1):
        planilha_saida.cell(row=1, column=col).alignment = Alignment(horizontal='center')
    
    # Salvar o arquivo de saída
    try:
        wb_saida.save('resumo_categorias.xlsx')
        print("Arquivo 'resumo_categorias.xlsx' criado com sucesso!")
    except Exception as e:
        print(f"Erro ao salvar o arquivo de saída: {e}")

if __name__ == "__main__":
    processar_planilha()