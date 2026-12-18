const historyForm = document.getElementById('history-form');
const patientCodeInput = document.getElementById('patient-code');
const searchBtn = document.getElementById('search-btn');
const message = document.getElementById('history-message');
const historyContent = document.getElementById('history-content');
const tableBody = document.getElementById('history-table-body');

function formatDate(value) {
    if (!value) return 'No disponible';

    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return 'No disponible';

    return date.toLocaleString('es-ES', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function formatScore(value) {
    if (value == null || value === '') return 'No disponible';

    const score = Number(value);
    return Number.isFinite(score) ? score.toFixed(2) : 'No disponible';
}

function formatMode(value) {
    if (value === 'Basica') return 'Básica';
    return value || 'No disponible';
}

function isValidPatientCode(value) {
    return typeof value === 'string' && value.trim().length > 0 && value.trim().length <= 50;
}

// Mostrar los datos de la última evaluación
function renderSummary(result) {
    const latest = result.historial[0];

    document.getElementById('history-patient').textContent = `Paciente: ${result.codigo_paciente}`;
    document.getElementById('total-evaluations').textContent = result.total_evaluaciones;
    document.getElementById('latest-score').textContent = `${formatScore(latest.score_global)} / 100`;

    const category = document.getElementById('latest-category');
    category.textContent = latest.categoria || 'No disponible';
    category.className = 'stat-value';
    category.style.color = '#475569';
}

function createCell(value) {
    const cell = document.createElement('td');
    cell.textContent = value ?? 'No disponible';
    return cell;
}

// Generar la tabla del historial
function renderHistory(history) {
    tableBody.replaceChildren();

    for (const evaluation of history) {
        const row = document.createElement('tr');
        const categoryCell = document.createElement('td');
        const categoryLabel = document.createElement('span');

        categoryLabel.className = 'tag';
        categoryLabel.style.color = '#475569';
        categoryLabel.style.backgroundColor = '#e2e8f0';
        categoryLabel.textContent = evaluation.categoria || 'No disponible';
        categoryCell.appendChild(categoryLabel);

        const actionCell = document.createElement('td');
        const viewButton = document.createElement('a');

        viewButton.className = 'btn btn-secondary';
        viewButton.textContent = 'Ver resultados';
        viewButton.href = 'resultados.html?id=' + encodeURIComponent(evaluation.id_prediccion);
        actionCell.appendChild(viewButton);

        row.append(
            createCell(evaluation.id_evaluacion),
            createCell(formatDate(evaluation.fecha_evaluacion)),
            createCell(formatMode(evaluation.modalidad)),
            createCell(`${formatScore(evaluation.score_global)} / 100`),
            categoryCell,
            createCell(evaluation.version_modelo || 'No disponible'),
            actionCell
        );

        tableBody.appendChild(row);
    }
}

// Buscar las evaluaciones del paciente
async function searchHistory(patientCode) {
    historyContent.hidden = true;
    tableBody.replaceChildren();

    if (!isValidPatientCode(patientCode)) {
        message.textContent = 'Introduzca un código de paciente válido (1-50 caracteres).';
        return;
    }

    patientCode = patientCode.trim();
    message.textContent = 'Consultando historial...';
    searchBtn.disabled = true;
    patientCodeInput.disabled = true;
    searchBtn.textContent = 'Buscando...';

    try {
        const result = await getPatientHistory(patientCode);

        if (!result || result.estado !== 'Correcto' || !Array.isArray(result.historial)) {
            throw new Error('La respuesta del servidor no es válida');
        }

        if (result.historial.length === 0) {
            message.textContent = 'No se han encontrado evaluaciones para este paciente.';
            return;
        }

        renderSummary(result);
        renderHistory(result.historial);
        historyContent.hidden = false;
        message.textContent = '';

    } catch (error) {
        console.error(error);
        message.textContent = `Error al consultar el historial: ${error.message}`;
    } finally {
        searchBtn.disabled = false;
        patientCodeInput.disabled = false;
        searchBtn.textContent = 'Buscar historial';
    }
}

historyForm.addEventListener('submit', event => {
    event.preventDefault();
    searchHistory(patientCodeInput.value.trim());
});

// Buscar automáticamente si venimos de resultados
const params = new URLSearchParams(window.location.search);
const initialCode = params.get('codigo');

if (initialCode !== null) {
    patientCodeInput.value = initialCode.trim();
    searchHistory(initialCode);
}