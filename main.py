from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime
import io
import os
import json
from werkzeug.utils import secure_filename
import pdfplumber

app = Flask(__name__)
CORS(app)

# Configurações
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'csv', 'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max

# Criar pasta de uploads se não existir
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Dados em memória (simular banco de dados)
dados_mtr = []
dados_reciclaveis = []
usuarios = {
    'admin': 'admin123'  # Usuário padrão
}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def processar_mtr_excel(df):
    """Processa dados de MTR do Excel"""
    indicadores = {}
    
    try:
        # Indicador 1: Total de Manifestos
        indicadores['total_manifestos'] = len(df)
        
        # Indicador 2: Distribuição por Situação
        if 'Situação' in df.columns:
            situacao_counts = df['Situação'].value_counts().to_dict()
            indicadores['distribuicao_situacao'] = situacao_counts
        
        # Indicador 3: Distribuição por Classe
        if 'Classe' in df.columns:
            classe_counts = df['Classe'].value_counts().to_dict()
            indicadores['distribuicao_classe'] = classe_counts
        
        # Indicador 4: Distribuição por Tratamento
        if 'Tratamento' in df.columns:
            tratamento_counts = df['Tratamento'].value_counts().to_dict()
            indicadores['distribuicao_tratamento'] = tratamento_counts
        
        # Indicador 5: Total de Resíduos
        if 'Quantidade recebida' in df.columns:
            total_residuos = pd.to_numeric(df['Quantidade recebida'], errors='coerce').sum()
            indicadores['total_residuos_kg'] = round(total_residuos, 2)
            indicadores['total_residuos_ton'] = round(total_residuos / 1000, 4)
        
        # Indicador 6: Taxa de Conformidade
        if 'Situação' in df.columns:
            recebidos = len(df[df['Situação'].str.contains('Recebido', case=False, na=False)])
            taxa = (recebidos / len(df) * 100) if len(df) > 0 else 0
            indicadores['taxa_conformidade'] = round(taxa, 1)
        
        return indicadores
    except Exception as e:
        return {'erro': str(e)}

def processar_reciclaveis_pdf(pdf_path):
    """Extrai dados de PDF de recicláveis"""
    dados = []
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                table = page.extract_table()
                if table:
                    for row in table:
                        dados.append(row)
        
        return dados
    except Exception as e:
        return {'erro': str(e)}

def gerar_graficos_mtr(df):
    """Gera gráficos para MTR"""
    graficos = {}
    
    try:
        # Gráfico 1: Distribuição por Situação
        if 'Situação' in df.columns:
            situacao_counts = df['Situação'].value_counts()
            fig = px.pie(
                values=situacao_counts.values,
                names=situacao_counts.index,
                title='Distribuição de Manifestos por Situação',
                color_discrete_sequence=['#005F73', '#94D2BD', '#FF6B6B', '#FFB703']
            )
            fig.update_layout(height=400)
            graficos['situacao'] = fig.to_json()
        
        # Gráfico 2: Distribuição por Classe
        if 'Classe' in df.columns:
            classe_counts = df['Classe'].value_counts()
            fig = px.bar(
                x=classe_counts.index,
                y=classe_counts.values,
                title='Distribuição de Resíduos por Classe',
                labels={'x': 'Classe', 'y': 'Quantidade'},
                color_discrete_sequence=['#005F73']
            )
            fig.update_layout(height=400, xaxis_tickangle=-45)
            graficos['classe'] = fig.to_json()
        
        # Gráfico 3: Distribuição por Tratamento
        if 'Tratamento' in df.columns:
            tratamento_counts = df['Tratamento'].value_counts()
            fig = px.bar(
                x=tratamento_counts.index,
                y=tratamento_counts.values,
                title='Distribuição de Tratamentos Realizados',
                labels={'x': 'Tipo de Tratamento', 'y': 'Quantidade'},
                color_discrete_sequence=['#94D2BD']
            )
            fig.update_layout(height=400, xaxis_tickangle=-45)
            graficos['tratamento'] = fig.to_json()
        
        # Gráfico 4: Quantidade por Classe
        if 'Classe' in df.columns and 'Quantidade recebida' in df.columns:
            df_copy = df.copy()
            df_copy['Quantidade recebida'] = pd.to_numeric(df_copy['Quantidade recebida'], errors='coerce')
            qtd_classe = df_copy.groupby('Classe')['Quantidade recebida'].sum()
            fig = px.bar(
                x=qtd_classe.index,
                y=qtd_classe.values,
                title='Quantidade Total de Resíduos por Classe',
                labels={'x': 'Classe', 'y': 'Quantidade (kg)'},
                color_discrete_sequence=['#0A8B8B']
            )
            fig.update_layout(height=400, xaxis_tickangle=-45)
            graficos['quantidade_classe'] = fig.to_json()
    
    except Exception as e:
        print(f"Erro ao gerar gráficos: {e}")
    
    return graficos

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/login', methods=['POST'])
def login():
    data = request.json
    usuario = data.get('usuario')
    senha = data.get('senha')
    
    if usuario in usuarios and usuarios[usuario] == senha:
        return jsonify({'sucesso': True, 'mensagem': 'Login realizado com sucesso'})
    else:
        return jsonify({'sucesso': False, 'mensagem': 'Usuário ou senha incorretos'}), 401

@app.route('/api/upload-mtr', methods=['POST'])
def upload_mtr():
    if 'file' not in request.files:
        return jsonify({'erro': 'Nenhum arquivo enviado'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'erro': 'Nenhum arquivo selecionado'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'erro': 'Formato de arquivo não permitido'}), 400
    
    try:
        # Ler arquivo
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)
        
        # Processar dados
        indicadores = processar_mtr_excel(df)
        graficos = gerar_graficos_mtr(df)
        
        # Salvar dados em memória
        global dados_mtr
        dados_mtr = df.to_dict('records')
        
        return jsonify({
            'sucesso': True,
            'indicadores': indicadores,
            'graficos': graficos,
            'total_linhas': len(df),
            'colunas': df.columns.tolist(),
            'dados': dados_mtr[:100]  # Primeiras 100 linhas
        })
    
    except Exception as e:
        return jsonify({'erro': f'Erro ao processar arquivo: {str(e)}'}), 500

@app.route('/api/upload-reciclaveis', methods=['POST'])
def upload_reciclaveis():
    if 'file' not in request.files:
        return jsonify({'erro': 'Nenhum arquivo enviado'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'erro': 'Nenhum arquivo selecionado'}), 400
    
    if not allowed_file(file.filename):
        return jsonify({'erro': 'Formato de arquivo não permitido'}), 400
    
    try:
        # Salvar arquivo temporário
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Processar PDF ou Excel
        if filename.endswith('.pdf'):
            dados = processar_reciclaveis_pdf(filepath)
        else:
            df = pd.read_excel(filepath) if filename.endswith(('.xlsx', '.xls')) else pd.read_csv(filepath)
            dados = df.to_dict('records')
        
        # Gerar gráficos para recicláveis
        if isinstance(dados, list) and len(dados) > 0:
            # Criar gráfico simples
            fig = px.bar(
                x=list(range(len(dados[:20]))),
                y=[1] * len(dados[:20]),
                title='Registros de Materiais Recicláveis',
                labels={'x': 'Registro', 'y': 'Quantidade'}
            )
            grafico = fig.to_json()
        else:
            grafico = None
        
        # Salvar dados em memória
        global dados_reciclaveis
        dados_reciclaveis = dados if isinstance(dados, list) else [dados]
        
        return jsonify({
            'sucesso': True,
            'total_registros': len(dados) if isinstance(dados, list) else 1,
            'grafico': grafico,
            'dados': dados[:50] if isinstance(dados, list) else [dados]
        })
    
    except Exception as e:
        return jsonify({'erro': f'Erro ao processar arquivo: {str(e)}'}), 500

@app.route('/api/dados-mtr', methods=['GET'])
def get_dados_mtr():
    return jsonify({'dados': dados_mtr})

@app.route('/api/dados-reciclaveis', methods=['GET'])
def get_dados_reciclaveis():
    return jsonify({'dados': dados_reciclaveis})

@app.route('/api/editar-mtr', methods=['POST'])
def editar_mtr():
    data = request.json
    indice = data.get('indice')
    campo = data.get('campo')
    valor = data.get('valor')
    
    try:
        if 0 <= indice < len(dados_mtr):
            dados_mtr[indice][campo] = valor
            return jsonify({'sucesso': True, 'mensagem': 'Dado atualizado com sucesso'})
        else:
            return jsonify({'erro': 'Índice inválido'}), 400
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/editar-reciclaveis', methods=['POST'])
def editar_reciclaveis():
    data = request.json
    indice = data.get('indice')
    campo = data.get('campo')
    valor = data.get('valor')
    
    try:
        if 0 <= indice < len(dados_reciclaveis):
            dados_reciclaveis[indice][campo] = valor
            return jsonify({'sucesso': True, 'mensagem': 'Dado atualizado com sucesso'})
        else:
            return jsonify({'erro': 'Índice inválido'}), 400
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/exportar-excel', methods=['POST'])
def exportar_excel():
    data = request.json
    tipo = data.get('tipo')  # 'mtr' ou 'reciclaveis'
    
    try:
        if tipo == 'mtr':
            df = pd.DataFrame(dados_mtr)
        else:
            df = pd.DataFrame(dados_reciclaveis)
        
        # Criar arquivo em memória
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False)
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'{tipo}_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
        )
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/deletar-registro', methods=['POST'])
def deletar_registro():
    data = request.json
    tipo = data.get('tipo')
    indice = data.get('indice')
    
    try:
        if tipo == 'mtr' and 0 <= indice < len(dados_mtr):
            dados_mtr.pop(indice)
            return jsonify({'sucesso': True})
        elif tipo == 'reciclaveis' and 0 <= indice < len(dados_reciclaveis):
            dados_reciclaveis.pop(indice)
            return jsonify({'sucesso': True})
        else:
            return jsonify({'erro': 'Índice inválido'}), 400
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
