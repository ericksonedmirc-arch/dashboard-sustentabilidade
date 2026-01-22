# Dashboard Indicadores de Sustentabilidade

Aplicativo web para processar e visualizar indicadores de sustentabilidade com foco em MTR (Manifestos de Transporte de Resíduos) e Materiais Recicláveis.

## 🚀 Funcionalidades

- **Dashboard MTR**: Upload e processamento de manifestos em Excel
- **Dashboard Recicláveis**: Upload e processamento de relatórios de saída (PDF/Excel)
- **Indicadores Automáticos**: Cálculo de métricas em tempo real
- **Gráficos Interativos**: Visualizações com Plotly
- **Tabelas Editáveis**: Edição de dados inline
- **Exportação**: Download de dados em Excel
- **Autenticação**: Login seguro
- **Responsivo**: Funciona em PC, tablet e celular

## 📋 Requisitos

- Python 3.8+
- Flask
- Pandas
- Plotly

## 🔧 Instalação

1. Clone o repositório:
```bash
git clone https://github.com/seu-usuario/dashboard-sustentabilidade.git
cd dashboard-sustentabilidade
```

2. Instale as dependências:
```bash
pip install -r requirements.txt
```

3. Execute o aplicativo:
```bash
python main.py
```

4. Acesse no navegador:
```
http://localhost:5000
```

## 🔐 Login Padrão

- **Usuário**: admin
- **Senha**: admin123

## 📁 Estrutura do Projeto

```
dashboard-sustentabilidade/
├── main.py                 # Backend Flask
├── requirements.txt        # Dependências
├── templates/
│   └── index.html         # Interface HTML
├── static/
│   ├── style.css          # Estilos
│   └── script.js          # Lógica JavaScript
├── uploads/               # Pasta para arquivos enviados
└── README.md              # Este arquivo
```

## 📊 Como Usar

### Upload de MTR
1. Clique na aba "MTR - Manifestos"
2. Selecione seu arquivo Excel (.xlsx ou .xls)
3. Aguarde o processamento
4. Visualize os indicadores e gráficos
5. Exporte os dados se necessário

### Upload de Recicláveis
1. Clique na aba "Recicláveis - Saída"
2. Selecione seu arquivo PDF ou Excel
3. Aguarde o processamento
4. Visualize os dados e gráficos
5. Exporte os dados se necessário

## 🛠️ Tecnologias

- **Backend**: Python, Flask
- **Frontend**: HTML5, CSS3, JavaScript
- **Visualização**: Plotly
- **Processamento de Dados**: Pandas
- **Leitura de PDF**: pdfplumber

## 📝 Formato de Arquivos Aceitos

- **MTR**: .xlsx, .xls
- **Recicláveis**: .pdf, .xlsx, .xls

## 🔄 Exportação de Dados

Todos os dados podem ser exportados em formato Excel (.xlsx) para análises adicionais ou backup.

## 📈 Indicadores Calculados

### MTR
- Total de Manifestos
- Taxa de Conformidade
- Total de Resíduos (kg/toneladas)
- Distribuição por Situação
- Distribuição por Classe
- Distribuição por Tratamento

### Recicláveis
- Total de Registros
- Quantidade de Materiais
- Distribuição por Tipo

## 🚀 Deploy no Replit

1. Crie uma conta em [Replit.com](https://replit.com)
2. Clique em "Create app"
3. Selecione "Import from GitHub"
4. Cole a URL deste repositório
5. Clique em "Import"
6. O aplicativo será executado automaticamente

## 📞 Suporte

Para dúvidas ou problemas, entre em contato com o desenvolvedor.

## 📄 Licença

Este projeto está sob licença MIT.

---

**Desenvolvido com ❤️ para sustentabilidade**
