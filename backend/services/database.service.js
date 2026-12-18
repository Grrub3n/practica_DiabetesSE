const pool=require('../config/db');

// Guardar una evaluación
async function savePrediction(patientCode, data, result) {
    const connection=await pool.getConnection();

    try {
        await connection.beginTransaction();

        // Crear paciente si no existe
        await connection.execute(
            `INSERT INTO pacientes (codigo_paciente)
             VALUES (?)
             ON DUPLICATE KEY UPDATE codigo_paciente=codigo_paciente`,
            [patientCode]
        );

        const [patients]=await connection.execute(
            `SELECT id_paciente FROM pacientes
             WHERE codigo_paciente=?`,
            [patientCode]
        );

        const patientId=patients[0].id_paciente;

        // Guardar evaluación
        const [evaluation]=await connection.execute(
            `INSERT INTO evaluaciones (id_paciente, datos_entrada)
             VALUES (?, ?)`,
            [patientId, JSON.stringify(data)]
        );

        const evaluationId=evaluation.insertId;

        // Guardar predicción global
        const [prediction]=await connection.execute(
            `INSERT INTO predicciones
             (id_evaluacion, score_global, categoria, modelo,
              modalidad, version_modelo, validado, disclaimer)
             VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
            [
                evaluationId,
                result.score,
                result.category,
                result.model,
                result.mode,
                result.model_version,
                result.validated,
                result.disclaimer
            ]
        );

        const predictionId=prediction.insertId;

        // Guardar resultados individuales
        for (const [name, individual] of Object.entries(result.individual_results)) {
            await connection.execute(
                `INSERT INTO resultados_modelos
                 (id_prediccion, subsistema, modelo, score,
                  peso, contribucion, categoria, detalles)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?)`,
                [
                    predictionId,
                    name,
                    individual.model,
                    individual.score,
                    result.weights[name],
                    result.contributions[name],
                    individual.category || null,
                    JSON.stringify(individual)
                ]
            );
        }

        await connection.commit();

        return {
            id_paciente: patientId,
            id_evaluacion: evaluationId,
            id_prediccion: predictionId
        };

    } catch (error) {
        await connection.rollback();
        throw error;
    } finally {
        connection.release();
    }
}

// Consultar historial
async function getPatientHistory(patientCode) {
    const [rows]=await pool.execute(
        `SELECT p.codigo_paciente, e.id_evaluacion,
                e.fecha_evaluacion, pr.id_prediccion,
                pr.score_global, pr.categoria, pr.modelo,
                pr.modalidad, pr.version_modelo,
                pr.validado, pr.fecha_prediccion
         FROM pacientes p
         INNER JOIN evaluaciones e ON p.id_paciente=e.id_paciente
         INNER JOIN predicciones pr ON e.id_evaluacion=pr.id_evaluacion
         WHERE p.codigo_paciente=?
         ORDER BY pr.fecha_prediccion DESC, pr.id_prediccion DESC`,
        [patientCode]
    );

    return rows;
}

// Consultar una predicción concreta
async function getPredictionById(predictionId) {
    const [predictions]=await pool.execute(
        `SELECT p.id_paciente, p.codigo_paciente,
                e.id_evaluacion, pr.id_prediccion,
                pr.score_global, pr.categoria, pr.modelo,
                pr.modalidad, pr.version_modelo,
                pr.validado, pr.disclaimer, pr.fecha_prediccion
         FROM predicciones pr
         INNER JOIN evaluaciones e ON pr.id_evaluacion=e.id_evaluacion
         INNER JOIN pacientes p ON e.id_paciente=p.id_paciente
         WHERE pr.id_prediccion=?`,
        [predictionId]
    );

    if (predictions.length===0) {
        return null;
    }

    const prediction=predictions[0];

    // Recuperar resultados individuales
    const [results]=await pool.execute(
        `SELECT subsistema, modelo, score, peso,
                contribucion, categoria, detalles
         FROM resultados_modelos
         WHERE id_prediccion=?
         ORDER BY id_resultado ASC`,
        [predictionId]
    );

    const individualResults={};
    const weights={};
    const contributions={};

    // Reconstruir los resultados
    for (const result of results) {
        const name=result.subsistema;
        let details=result.detalles;

        if (typeof details==='string') {
            details=JSON.parse(details);
        }

        individualResults[name]={
            ...(details || {}),
            score: Number(result.score),
            model: result.modelo
        };

        if (result.categoria!==null) {
            individualResults[name].category=result.categoria;
        }

        weights[name]=Number(result.peso);
        contributions[name]=Number(result.contribucion);
    }

    return {
        estado: 'Correcto',
        codigo_paciente: prediction.codigo_paciente,
        id_paciente: prediction.id_paciente,
        id_evaluacion: prediction.id_evaluacion,
        id_prediccion: prediction.id_prediccion,
        fecha_prediccion: prediction.fecha_prediccion,
        version_modelo: prediction.version_modelo,
        prediccion: {
            score: Number(prediction.score_global),
            category: prediction.categoria,
            model: prediction.modelo,
            model_version: prediction.version_modelo,
            mode: prediction.modalidad,
            mental_included: Object.prototype.hasOwnProperty.call(individualResults, 'mental'),
            weights: weights,
            contributions: contributions,
            individual_results: individualResults,
            validated: Boolean(prediction.validado),
            disclaimer: prediction.disclaimer
        }
    };
}

module.exports={savePrediction, getPatientHistory, getPredictionById};