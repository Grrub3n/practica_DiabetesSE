const {predictHybrid}=require('../services/python.service');
const {savePrediction, getPatientHistory, getPredictionById}=require('../services/database.service');

// Crear una predicción
async function createPrediction(req, res) {
    try {
        const {codigo_paciente, datos}=req.body || {};

        // Validar los datos recibidos
        if (typeof codigo_paciente!== 'string' ||
            !codigo_paciente.trim() ||
            codigo_paciente.length > 50 ||
            !datos ||
            typeof datos!== 'object' ||
            Array.isArray(datos)) {

            return res.status(400).json({
                estado: 'Error',
                mensaje: 'Codigo de paciente o datos no validos'
            });
        }

        const requiredBlocks=['diabetes', 'lifestyle'];

        for (const block of requiredBlocks) {
            if (!datos[block] || typeof datos[block] !== 'object' || Array.isArray(datos[block])) {
                return res.status(400).json({
                    estado: 'Error',
                    mensaje: `Bloque no valido: ${block}`
                });
            }
        }

        // Validar salud mental si se incluye
        if (Object.prototype.hasOwnProperty.call(datos, 'mental') &&
            (!datos.mental || typeof datos.mental !== 'object' || Array.isArray(datos.mental))) {

            return res.status(400).json({
                estado: 'Error',
                mensaje: 'Bloque mental no valido'
            });
        }

        // Ejecutar Python
        console.log('Ejecutando Python...');
        const result=await predictHybrid(datos);

        // Guardar en MySQL
        console.log('Guardando en MySQL...');
        const ids=await savePrediction(codigo_paciente.trim(), datos, result);

        res.status(201).json({
            estado: 'Correcto',
            mensaje: 'Prediccion guardada en MySQL',
            ...ids,
            prediccion: result
        });

    } catch (error) {
        console.error('Error de prediccion:', error.message);

        res.status(500).json({
            estado: 'Error',
            mensaje: 'No se pudo completar la prediccion'
        });
    }
}

// Consultar el historial
async function getHistory(req, res) {
    try {
        const patientCode=req.params.codigo;

        if (!patientCode.trim() || patientCode.length > 50) {
            return res.status(400).json({
                estado: 'Error',
                mensaje: 'Codigo de paciente no valido'
            });
        }

        const history=await getPatientHistory(patientCode.trim());

        res.json({
            estado: 'Correcto',
            codigo_paciente: patientCode,
            total_evaluaciones: history.length,
            historial: history
        });

    } catch (error) {
        console.error('Error de historial:', error.message);

        res.status(500).json({
            estado: 'Error',
            mensaje: 'No se pudo recuperar el historial'
        });
    }
}

// Consultar una predicción concreta
async function getPrediction(req, res) {
    try {
        const predictionId=Number(req.params.id);

        if (!Number.isSafeInteger(predictionId) || predictionId<= 0) {
            return res.status(400).json({
                estado: 'Error',
                mensaje: 'Identificador de prediccion no valido'
            });
        }

        const result=await getPredictionById(predictionId);

        if (!result) {
            return res.status(404).json({
                estado: 'Error',
                mensaje: 'Prediccion no encontrada'
            });
        }

        return res.status(200).json(result);

    } catch (error) {
        console.error(error.message);

        return res.status(500).json({
            estado: 'Error',
            mensaje: 'Error al recuperar la prediccion'
        });
    }
}

module.exports={createPrediction, getHistory, getPrediction};