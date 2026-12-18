const savedResult = sessionStorage.getItem('predictionResult');
let patientCode = sessionStorage.getItem('patientCode');
const resultsContent = document.getElementById('results-content');
const noResults = document.getElementById('no-results');

const subsystemInfo = {
    diabetes: {name: 'Salud física y diabetes', color: '#2563eb'},
    lifestyle: {name: 'Estilo de vida', color: '#0d9488'},
    mental: {name: 'Salud mental', color: '#9333ea'}
};

const modelNames = {
    Random_forest: 'Random Forest',
    Logistic_regression: 'Regresión logística',
    Hist_gradient_boosting: 'HistGradientBoosting',
    Weighted_rules_KMeans: 'Reglas ponderadas y K-Means',
    KMeans: 'K-Means',
    Hybrid_model: 'Sistema híbrido'
};

const categoryColors = {
    'Muy bajo': '#16a34a',
    'Bajo': '#65a30d',
    'Medio': '#ca8a04',
    'Alto': '#ea580c',
    'Muy alto': '#dc2626'
};

const globalColor = '#475569';

function formatScore(value) {
    return Number(value).toFixed(2);
}

function formatWeight(value) {
    return (Number(value) * 100).toFixed(2);
}

function formatModel(model) {
    return modelNames[model] || model || 'No disponible';
}

function clampScore(value) {
    return Math.max(0, Math.min(100, Number(value)));
}

function formatDate(value) {
    if (!value) return 'No disponible';

    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return 'No disponible';

    return date.toLocaleString('es-ES');
}

function appendText(container, text) {
    const paragraph = document.createElement('p');
    paragraph.textContent = text;
    container.appendChild(paragraph);
}

// Información de la evaluación
function renderEvaluationInfo(response) {
    const prediction = response.prediccion;
    const includeMental = Object.prototype.hasOwnProperty.call(prediction.individual_results, 'mental');
    const mode = includeMental ? 'Completa' : 'Básica';
    const version = prediction.model_version || response.version_modelo || 'No disponible';
    document.getElementById('patient-info').textContent = `Paciente: ${patientCode || 'Sin código'}`;
    document.getElementById('evaluation-mode').textContent = `Evaluación ${mode.toLowerCase()}`;
    document.getElementById('model-version').textContent = `Versión: ${version}`;
    document.getElementById('prediction-info').textContent = `Evaluación nº ${response.id_evaluacion} · Predicción nº ${response.id_prediccion}`;
    document.getElementById('prediction-date').textContent = `Fecha: ${formatDate(response.fecha_prediccion)}`;
    document.getElementById('mental-notice').hidden = includeMental;
    document.getElementById('mental-range-notice').hidden = prediction.individual_results.mental?.out_of_observed_range !== true;

    document.getElementById('validation-status').textContent = prediction.validated === true
        ? 'Estado de validación registrado: Sí.'
        : 'Estado de validación: No validado clínicamente.';
    if (patientCode) {
        document.getElementById('history-link').href = 'historial.html?codigo=' + encodeURIComponent(patientCode);
    }
}

// Resultado del modelo de diabetes
function renderDiabetesResult(prediction) {
    const result = prediction.individual_results.diabetes;
    if (!result) {
        throw new Error('No se ha encontrado el resultado de diabetes');
    }
    const score = Number(result.score);
    const category = result.category || 'No disponible';
    const color = categoryColors[category] || '#475569';
    document.getElementById('diabetes-score').textContent = formatScore(score);
    const categoryElement = document.getElementById('diabetes-category');
    categoryElement.textContent = `Categoría relativa: ${category}`;
    categoryElement.style.color = color;
    document.getElementById('diabetes-model').textContent = `Algoritmo: ${formatModel(result.model)}`;
    const circle = document.getElementById('diabetes-circle');
    const position = clampScore(score);
    circle.style.background = `conic-gradient(${color} ${position}%, #e2e8f0 ${position}%)`;
}

// Resultado global del sistema híbrido
function renderGlobalResult(response) {
    const prediction = response.prediccion;
    const score = Number(prediction.score);
    const category = prediction.category;
    document.getElementById('global-score').textContent = formatScore(score);
    const categoryElement = document.getElementById('global-category');
    categoryElement.textContent = `Nivel descriptivo: ${category}`;
    categoryElement.style.color = globalColor;
    document.getElementById('result-description').textContent = `Índice híbrido experimental de ${formatScore(score)} sobre 100. No representa una probabilidad clínica.`;
    const circle = document.getElementById('score-circle');
    const position = clampScore(score);
    circle.style.background = `conic-gradient(${globalColor} ${position}%, #e2e8f0 ${position}%)`;
    document.getElementById('scale-marker').style.left = `${position}%`;
    document.getElementById('total-score').textContent = `${formatScore(score)} / 100`;
    document.getElementById('disclaimer').textContent = prediction.disclaimer || 'Sistema experimental sin validación clínica.';
}

// Información adicional de salud mental
function renderMentalDetails(card, result) {
    if (result.symptom_count != null) {
        appendText(card, `Síntomas presentes: ${result.symptom_count} de ${result.n_features ?? 30}`);
    }

    if (result.ml_probability != null) {
        appendText(card, `Salida probabilística del clasificador: ${formatScore(result.ml_probability)}%`);
    }

    if (result.symptom_score != null) {
        appendText(card, `Puntuación por número de síntomas: ${formatScore(result.symptom_score)} / 100`);
    }

    if (result.internal_weights) {
        const weights = result.internal_weights;

        appendText(card, `Peso interno del clasificador: ${formatWeight(weights.machine_learning)}%`);
        appendText(card, `Peso interno del recuento de síntomas: ${formatWeight(weights.symptoms)}%`);
    }

    appendText(card, 'La puntuación no constituye un diagnóstico ni una medida clínica de gravedad psicológica.');
}

// Crear las tarjetas de los subsistemas
function renderIndividualResults(prediction) {
    const container = document.getElementById('individual-results');
    container.replaceChildren();
    const results = Object.entries(prediction.individual_results);
    container.classList.toggle('two-columns', results.length === 2);
    for (const [key, result] of results) {
        const info = subsystemInfo[key];
        if (!info) continue;
        const score = Number(result.score);
        const weight = prediction.weights[key];
        const card = document.createElement('article');
        card.className = 'card individual-card';
        const title = document.createElement('h3');
        title.textContent = info.name;
        const scoreElement = document.createElement('div');
        scoreElement.className = 'individual-score';
        scoreElement.style.color = info.color;
        scoreElement.textContent = `${formatScore(score)} / 100`;
        const description = document.createElement('p');
        description.textContent = formatModel(result.model);
        const track = document.createElement('div');
        track.className = 'score-track';

        const bar = document.createElement('div');
        bar.className = 'score-fill';
        bar.style.width = `${clampScore(score)}%`;
        bar.style.background = info.color;
        track.appendChild(bar);
        const weightElement = document.createElement('p');
        weightElement.textContent = `Peso en el índice: ${formatWeight(weight)}%`;

        card.append(title, scoreElement, description, track, weightElement);

        if (result.model_version) {
            appendText(card, `Versión del subsistema: ${result.model_version}`);
        }

        if (result.category) {
            const categoryLabel = key === 'diabetes' ? 'Categoría relativa' : 'Categoría descriptiva';
            appendText(card, `${categoryLabel}: ${result.category}`);
        }

        if (key === 'lifestyle') {
            if (result.cluster != null) {
                appendText(card, `Grupo de hábitos identificado: ${result.cluster}`);
            }

            appendText(card, 'La puntuación describe los hábitos considerados por el subsistema.');
        }

        if (key === 'mental') {
            renderMentalDetails(card, result);
        }

        container.appendChild(card);
    }
}

// Mostrar cuánto aporta cada subsistema
function renderContributions(prediction) {
    const container = document.getElementById('contribution-results');
    container.replaceChildren();
    for (const [key, contribution] of Object.entries(prediction.contributions)) {
        const info = subsystemInfo[key];
        if (!info) continue;
        const score = prediction.individual_results[key].score;
        const weight = prediction.weights[key];
        const row = document.createElement('div');
        row.className = 'contribution-row';
        const label = document.createElement('div');
        const title = document.createElement('strong');
        title.textContent = info.name;
        const calculation = document.createElement('p');
        calculation.textContent = `${formatScore(score)} × ${formatWeight(weight)}%`;
        label.append(title, calculation);
        const value = document.createElement('strong');
        value.style.color = info.color;
        value.textContent = `+${formatScore(contribution)} puntos`;
        row.append(label, value);
        container.appendChild(row);
    }
}

// Recuperar y mostrar los resultados
async function initializeResults() {
    try {
        const params = new URLSearchParams(window.location.search);
        const predictionId = params.get('id');
        let response;
        if (predictionId !== null) {
            const numericId = Number(predictionId);
            if (!Number.isSafeInteger(numericId) || numericId <= 0) {
                throw new Error('Identificador de predicción no válido');
            }
            response = await getPredictionById(numericId);
            patientCode = response.codigo_paciente;
        } else {
            if (!savedResult) {
                noResults.hidden = false;
                return;
            }
            response = JSON.parse(savedResult);
            patientCode = response.codigo_paciente || patientCode;
        }
        if (!response || response.estado !== 'Correcto' ||
            !response.prediccion ||
            !response.prediccion.individual_results ||
            !response.prediccion.weights ||
            !response.prediccion.contributions) {
            throw new Error('Resultado no válido');
        }
        renderEvaluationInfo(response);
        renderDiabetesResult(response.prediccion);
        renderGlobalResult(response);
        renderIndividualResults(response.prediccion);
        renderContributions(response.prediccion);
        resultsContent.hidden = false;
        noResults.hidden = true;
    } catch (error) {
        console.error(error);
        resultsContent.hidden = true;
        noResults.hidden = false;
        noResults.querySelector('p').textContent = `No se ha podido recuperar la evaluación: ${error.message}`;
    }
}

document.getElementById('print-btn').addEventListener('click', () => {
    window.print();
});

initializeResults();