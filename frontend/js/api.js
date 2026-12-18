const API_URL = '/api';

async function apiRequest(endpoint, options = {}) {
    let response;
    let result;

    try {
        response = await fetch(API_URL + endpoint, options);
    } catch (error) {
        throw new Error('No se ha podido conectar con el servidor.');
    }

    try {
        result = await response.json();
    } catch (error) {
        throw new Error(`Respuesta no válida del servidor (HTTP ${response.status}).`);
    }

    if (!response.ok) {
        throw new Error(result?.mensaje || `Error de comunicación (HTTP ${response.status}).`);
    }

    return result;
}

// Enviar los datos para realizar la predicción
async function createPrediction(patientCode, data) {
    return apiRequest('/predict', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
            codigo_paciente: patientCode,
            datos: data
        })
    });
}

// Consultar el historial
async function getPatientHistory(patientCode) {
    return apiRequest('/history/' + encodeURIComponent(patientCode));
}

async function checkServer() {
    return apiRequest('/health');
}

async function getPredictionById(predictionId) {
    return apiRequest('/prediction/' + encodeURIComponent(predictionId));
}