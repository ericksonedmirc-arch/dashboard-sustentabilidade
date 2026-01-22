// Elementos do DOM
const loginSection = document.getElementById('loginSection');
const dashboardSection = document.getElementById('dashboardSection');
const loginForm = document.getElementById('loginForm');
const fileMTR = document.getElementById('fileMTR');
const fileReciclaveis = document.getElementById('fileReciclaveis');
const uploadAreaMTR = document.getElementById('uploadAreaMTR');
const uploadAreaReciclaveis = document.getElementById('uploadAreaReciclaveis');

let usuarioLogado = false;

// Login
loginForm.addEventListener('submit', async (e) => {
    e.preventDefault();
    const usuario = document.getElementById('usuario').value;
    const senha = document.getElementById('senha').value;

    try {
        const response = await fetch('/api/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ usuario, senha })
        });

        const data = await response.json();

        if (data.sucesso) {
            usuarioLogado = true;
            loginSection.style.display = 'none';
            dashboardSection.style.display = 'block';
            mostrarSucesso('Login realizado com sucesso!');
        } else {
            mostrarErro(data.mensagem);
        }
    } catch (error) {
        mostrarErro('Erro ao fazer login: ' + error.message);
    }
});

function logout() {
    usuarioLogado = false;
    loginSection.style.display = 'flex';
    dashboardSection.style.display = 'none';
    loginForm.reset();
}

// Upload MTR
fileMTR.addEventListener('change', () => processarUploadMTR());
uploadAreaMTR.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadAreaMTR.classList.add('dragover');
});
uploadAreaMTR.addEventListener('dragleave', () => uploadAreaMTR.classList.remove('dragover'));
uploadAreaMTR.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadAreaMTR.classList.remove('dragover');
    fileMTR.files = e.dataTransfer.files;
    processarUploadMTR();
});

// Upload Recicláveis
fileReciclaveis.addEventListener('change', () => processarUploadReciclaveis());
uploadAreaReciclaveis.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadAreaReciclaveis.classList.add('dragover');
});
uploadAreaReciclaveis.addEventListener('dragleave', () => uploadAreaReciclaveis.classList.remove('dragover'));
uploadAreaReciclaveis.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadAreaReciclaveis.classList.remove('dragover');
    fileReciclaveis.files = e.dataTransfer.files;
    processarUploadReciclaveis();
});

async function processarUploadMTR() {
    const file = fileMTR.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    document.getElementById('loadingMTR').style.display = 'block';

    try {
        const response = await fetch('/api/upload-mtr', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        document.getElementById('loadingMTR').style.display = 'none';

        if (data.sucesso) {
            mostrarDadosMTR(data);
            mostrarSucesso(`✓ ${data.total_linhas} registros processados com sucesso!`);
        } else {
            mostrarErro(data.erro);
        }
    } catch (error) {
        document.getElementById('loadingMTR').style.display = 'none';
        mostrarErro('Erro ao processar arquivo: ' + error.message);
    }
}

async function processarUploadReciclaveis() {
    const file = fileReciclaveis.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append('file', file);

    document.getElementById('loadingReciclaveis').style.display = 'block';

    try {
        const response = await fetch('/api/upload-reciclaveis', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();
        document.getElementById('loadingReciclaveis').style.display = 'none';

        if (data.sucesso) {
            mostrarDadosReciclaveis(data);
            mostrarSucesso(`✓ ${data.total_registros} registros processados com sucesso!`);
        } else {
            mostrarErro(data.erro);
        }
    } catch (error) {
        document.getElementById('loadingReciclaveis').style.display = 'none';
        mostrarErro('Erro ao processar arquivo: ' + error.message);
    }
}

function mostrarDadosMTR(data) {
    const { indicadores, graficos, dados } = data;

    // KPIs
    const kpiGrid = document.getElementById('kpiGridMTR');
    kpiGrid.innerHTML = '';

    const kpis = [
        { label: 'Total de Manifestos', valor: indicadores.total_manifestos, unidade: 'registros' },
        { label: 'Taxa de Conformidade', valor: indicadores.taxa_conformidade, unidade: '%' },
        { label: 'Total de Resíduos', valor: indicadores.total_residuos_ton, unidade: 'toneladas' }
    ];

    kpis.forEach(kpi => {
        if (kpi.valor !== undefined) {
            const card = document.createElement('div');
            card.className = 'kpi-card';
            card.innerHTML = `
                <h3>${kpi.label}</h3>
                <div class="kpi-value">${kpi.valor}</div>
                <div class="kpi-unit">${kpi.unidade}</div>
            `;
            kpiGrid.appendChild(card);
        }
    });

    // Gráficos
    const chartsGrid = document.getElementById('chartsGridMTR');
    chartsGrid.innerHTML = '';

    if (graficos.situacao) {
        const chartDiv = document.createElement('div');
        chartDiv.className = 'chart-container';
        chartDiv.innerHTML = '<h3>Distribuição por Situação</h3><div id="chart-situacao" class="chart"></div>';
        chartsGrid.appendChild(chartDiv);
        const plotData = JSON.parse(graficos.situacao);
        Plotly.newPlot('chart-situacao', plotData.data, plotData.layout, { responsive: true });
    }

    if (graficos.classe) {
        const chartDiv = document.createElement('div');
        chartDiv.className = 'chart-container';
        chartDiv.innerHTML = '<h3>Distribuição por Classe</h3><div id="chart-classe" class="chart"></div>';
        chartsGrid.appendChild(chartDiv);
        const plotData = JSON.parse(graficos.classe);
        Plotly.newPlot('chart-classe', plotData.data, plotData.layout, { responsive: true });
    }

    if (graficos.tratamento) {
        const chartDiv = document.createElement('div');
        chartDiv.className = 'chart-container';
        chartDiv.innerHTML = '<h3>Distribuição de Tratamentos</h3><div id="chart-tratamento" class="chart"></div>';
        chartsGrid.appendChild(chartDiv);
        const plotData = JSON.parse(graficos.tratamento);
        Plotly.newPlot('chart-tratamento', plotData.data, plotData.layout, { responsive: true });
    }

    // Tabela
    const tableDiv = document.getElementById('tableMTR');
    if (dados && dados.length > 0) {
        let html = '<table><thead><tr>';
        Object.keys(dados[0]).forEach(key => {
            html += `<th>${key}</th>`;
        });
        html += '</tr></thead><tbody>';

        dados.forEach((row, idx) => {
            html += '<tr>';
            Object.values(row).forEach(val => {
                html += `<td>${val || '-'}</td>`;
            });
            html += '</tr>';
        });

        html += '</tbody></table>';
        tableDiv.innerHTML = html;
    }

    document.getElementById('mtrDashboard').style.display = 'block';
}

function mostrarDadosReciclaveis(data) {
    const { total_registros, grafico, dados } = data;

    // KPIs
    const kpiGrid = document.getElementById('kpiGridReciclaveis');
    kpiGrid.innerHTML = '';

    const card = document.createElement('div');
    card.className = 'kpi-card';
    card.innerHTML = `
        <h3>Total de Registros</h3>
        <div class="kpi-value">${total_registros}</div>
        <div class="kpi-unit">registros</div>
    `;
    kpiGrid.appendChild(card);

    // Gráfico
    const chartsGrid = document.getElementById('chartsGridReciclaveis');
    chartsGrid.innerHTML = '';

    if (grafico) {
        const chartDiv = document.createElement('div');
        chartDiv.className = 'chart-container';
        chartDiv.innerHTML = '<h3>Materiais Recicláveis</h3><div id="chart-reciclaveis" class="chart"></div>';
        chartsGrid.appendChild(chartDiv);
        const plotData = JSON.parse(grafico);
        Plotly.newPlot('chart-reciclaveis', plotData.data, plotData.layout, { responsive: true });
    }

    // Tabela
    const tableDiv = document.getElementById('tableReciclaveis');
    if (dados && dados.length > 0) {
        let html = '<table><thead><tr>';
        if (typeof dados[0] === 'object') {
            Object.keys(dados[0]).forEach(key => {
                html += `<th>${key}</th>`;
            });
        }
        html += '</tr></thead><tbody>';

        dados.forEach((row, idx) => {
            html += '<tr>';
            if (typeof row === 'object') {
                Object.values(row).forEach(val => {
                    html += `<td>${val || '-'}</td>`;
                });
            } else {
                html += `<td>${row}</td>`;
            }
            html += '</tr>';
        });

        html += '</tbody></table>';
        tableDiv.innerHTML = html;
    }

    document.getElementById('reciclaveisDashboard').style.display = 'block';
}

function mudarAba(aba) {
    // Remover active de todos os botões
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(content => content.classList.remove('active'));

    // Adicionar active ao botão clicado
    event.target.classList.add('active');

    // Mostrar conteúdo
    if (aba === 'mtr') {
        document.getElementById('mtrSection').classList.add('active');
    } else {
        document.getElementById('reciclaveisSe ction').classList.add('active');
    }
}

async function exportarExcel(tipo) {
    try {
        const response = await fetch('/api/exportar-excel', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ tipo })
        });

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `${tipo}_${new Date().toISOString().split('T')[0]}.xlsx`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

        mostrarSucesso('Arquivo exportado com sucesso!');
    } catch (error) {
        mostrarErro('Erro ao exportar: ' + error.message);
    }
}

function limparMTR() {
    fileMTR.value = '';
    document.getElementById('mtrDashboard').style.display = 'none';
    uploadAreaMTR.style.display = 'block';
}

function limparReciclaveis() {
    fileReciclaveis.value = '';
    document.getElementById('reciclaveisDashboard').style.display = 'none';
    uploadAreaReciclaveis.style.display = 'block';
}

function mostrarErro(mensagem) {
    const errorDiv = document.getElementById('errorMessage');
    errorDiv.textContent = '✗ ' + mensagem;
    errorDiv.style.display = 'block';
    setTimeout(() => errorDiv.style.display = 'none', 5000);
}

function mostrarSucesso(mensagem) {
    const successDiv = document.getElementById('successMessage');
    successDiv.textContent = mensagem;
    successDiv.style.display = 'block';
    setTimeout(() => successDiv.style.display = 'none', 5000);
}
