import base64
import logging
import os
from io import BytesIO
from collections import defaultdict
from django.shortcuts import render
from django.http import HttpResponse, JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_protect
from django.contrib import messages
# Removendo import direto de openpyxl para evitar falha ao iniciar sem a lib
# from openpyxl import load_workbook, Workbook

logger = logging.getLogger('planilhas')

def validate_file(uploaded_file):
    """Valida o arquivo enviado"""
    errors = []
    
    # Verifica se arquivo foi enviado
    if not uploaded_file:
        errors.append('Nenhum arquivo foi enviado')
        return errors
    
    # Verifica tamanho do arquivo
    if uploaded_file.size > settings.MAX_UPLOAD_SIZE:
        size_mb = settings.MAX_UPLOAD_SIZE / (1024 * 1024)
        errors.append(f'Arquivo muito grande. Tamanho máximo: {size_mb:.1f}MB')
    
    # Verifica extensão do arquivo
    file_ext = os.path.splitext(uploaded_file.name)[1].lower()
    if file_ext not in settings.ALLOWED_FILE_EXTENSIONS:
        allowed = ', '.join(settings.ALLOWED_FILE_EXTENSIONS)
        errors.append(f'Tipo de arquivo não permitido. Permitidos: {allowed}')
    
    # Verifica nome do arquivo
    if len(uploaded_file.name) > 255:
        errors.append('Nome do arquivo muito longo')
    
    return errors

@csrf_protect
def index(request):
    context = {}
    
    if request.method == 'POST':
        logger.info(f'Upload iniciado - Arquivo: {request.FILES.get("file", "N/A")}')
        
        # Importa openpyxl apenas quando necessário
        try:
            from openpyxl import load_workbook, Workbook
            from openpyxl.styles import Font, PatternFill, Alignment
        except ImportError:
            logger.error('Dependência openpyxl não encontrada')
            messages.error(request, 'Dependência ausente: instale openpyxl na venv')
            return render(request, 'index.html', context)
        
        uploaded_file = request.FILES.get('file')
        
        # Validação do arquivo
        validation_errors = validate_file(uploaded_file)
        if validation_errors:
            for error in validation_errors:
                messages.error(request, error)
                logger.warning(f'Validação falhou: {error}')
            return render(request, 'index.html', context)
        
        try:
            wb_entrada = load_workbook(filename=uploaded_file)
            planilha_entrada = wb_entrada.active
            logger.info(f'Arquivo carregado com sucesso: {uploaded_file.name}')
        except Exception as e:
            error_msg = f'Erro ao ler o arquivo: {str(e)}'
            logger.error(error_msg)
            messages.error(request, error_msg)
            return render(request, 'index.html', context)

        if planilha_entrada.max_row <= 1:
            error_msg = 'A planilha não contém dados além do cabeçalho'
            logger.warning(error_msg)
            messages.error(request, error_msg)
            return render(request, 'index.html', context)

        # Cabeçalhos esperados
        try:
            cabecalhos = [planilha_entrada.cell(row=1, column=i).value for i in range(1, planilha_entrada.max_column + 1)]
            colunas_necessarias = ['Categoria', 'Produto', 'Quantidade', 'Preço']
            indices = {}
            
            for coluna in colunas_necessarias:
                if coluna in cabecalhos:
                    indices[coluna] = cabecalhos.index(coluna) + 1
                else:
                    error_msg = f"Coluna obrigatória ausente: '{coluna}'"
                    logger.error(error_msg)
                    messages.error(request, error_msg)
                    return render(request, 'index.html', context)
        except Exception as e:
            error_msg = f'Erro ao processar cabeçalhos: {str(e)}'
            logger.error(error_msg)
            messages.error(request, error_msg)
            return render(request, 'index.html', context)

        # Processamento dos dados
        try:
            dados_por_categoria = defaultdict(list)
            linhas_processadas = 0
            
            for row in range(2, planilha_entrada.max_row + 1):
                categoria = planilha_entrada.cell(row=row, column=indices['Categoria']).value
                produto = planilha_entrada.cell(row=row, column=indices['Produto']).value
                
                # Pula linhas vazias
                if not categoria and not produto:
                    continue
                
                try:
                    quantidade = float(planilha_entrada.cell(row=row, column=indices['Quantidade']).value or 0)
                    preco = float(planilha_entrada.cell(row=row, column=indices['Preço']).value or 0)
                    subtotal = quantidade * preco
                except (ValueError, TypeError) as e:
                    logger.warning(f'Erro na linha {row}: valores numéricos inválidos - {str(e)}')
                    quantidade = 0
                    preco = 0
                    subtotal = 0
                
                dados_por_categoria[categoria].append({
                    'Produto': produto,
                    'Quantidade': quantidade,
                    'Preço': preco,
                    'Subtotal': subtotal,
                })
                linhas_processadas += 1

            logger.info(f'Processadas {linhas_processadas} linhas de dados')

            # Cálculo dos subtotais
            subtotais = {}
            total_geral = 0
            for categoria, produtos in dados_por_categoria.items():
                s = sum(p['Subtotal'] for p in produtos)
                subtotais[categoria] = s
                total_geral += s

            # Criar workbook de saída em memória
            wb_saida = Workbook()
            ws = wb_saida.active
            ws.title = 'Resumo por Categoria'

            estilo_cabecalho = Font(bold=True)
            estilo_subtotal = Font(bold=True)
            fundo_subtotal = PatternFill(start_color='FFFF00', end_color='FFFF00', fill_type='solid')
            estilo_total = Font(bold=True)
            fundo_total = PatternFill(start_color='92D050', end_color='92D050', fill_type='solid')

            cabecalhos_saida = ['Categoria', 'Produto', 'Quantidade', 'Preço', 'Subtotal']
            for col, cab in enumerate(cabecalhos_saida, 1):
                c = ws.cell(row=1, column=col, value=cab)
                c.font = estilo_cabecalho
                c.alignment = Alignment(horizontal='center')

            linha = 2
            for categoria, produtos in dados_por_categoria.items():
                for p in produtos:
                    ws.cell(row=linha, column=1, value=categoria)
                    ws.cell(row=linha, column=2, value=p['Produto'])
                    ws.cell(row=linha, column=3, value=p['Quantidade'])
                    c_preco = ws.cell(row=linha, column=4, value=p['Preço'])
                    c_preco.number_format = '#,##0.00'
                    c_sub = ws.cell(row=linha, column=5, value=p['Subtotal'])
                    c_sub.number_format = '#,##0.00'
                    linha += 1

                ws.cell(row=linha, column=1, value=f'Subtotal - {categoria}')
                ws.merge_cells(start_row=linha, start_column=1, end_row=linha, end_column=4)
                for col in range(1, 5):
                    c = ws.cell(row=linha, column=col)
                    c.font = estilo_subtotal
                    c.fill = fundo_subtotal
                c_subcat = ws.cell(row=linha, column=5, value=subtotais[categoria])
                c_subcat.font = estilo_subtotal
                c_subcat.fill = fundo_subtotal
                c_subcat.number_format = '#,##0.00'
                linha += 1

            ws.cell(row=linha, column=1, value='TOTAL GERAL')
            ws.merge_cells(start_row=linha, start_column=1, end_row=linha, end_column=4)
            for col in range(1, 5):
                c = ws.cell(row=linha, column=col)
                c.font = estilo_total
                c.fill = fundo_total
            c_total = ws.cell(row=linha, column=5, value=total_geral)
            c_total.font = estilo_total
            c_total.fill = fundo_total
            c_total.number_format = '#,##0.00'

            output = BytesIO()
            wb_saida.save(output)
            output.seek(0)
            b64 = base64.b64encode(output.getvalue()).decode('utf-8')
            href = 'data:application/vnd.openxmlformats-officedocument.spreadsheetml.sheet;base64,' + b64

            logger.info(f'Processamento concluído com sucesso. Total geral: R$ {total_geral:.2f}')
            messages.success(request, f'Processamento concluído! {linhas_processadas} linhas processadas. Total: R$ {total_geral:.2f}')
            context['download_href'] = href
            context['download_name'] = 'resumo_categorias.xlsx'
            
        except Exception as e:
            error_msg = f'Erro durante o processamento: {str(e)}'
            logger.error(error_msg, exc_info=True)
            messages.error(request, error_msg)
            return render(request, 'index.html', context)

    return render(request, 'index.html', context)