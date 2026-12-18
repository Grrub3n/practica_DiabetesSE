
const { spawnSync } = require('child_process');
const path = require('path');

async function testAPI() {

    try {

        // Obtener las variables del modelo mental
        const pythonPath = process.env.PYTHON_PATH || path.join(
            __dirname, '.venv', ...(process.platform==='win32' ? ['Scripts', 'python.exe'] : ['bin', 'python'])
        );

        const featureResult = spawnSync(
            pythonPath,
            [
                '-c',
                "import sys, json; sys.path.insert(0, 'machine_learning'); from predict_mental import features; print(json.dumps(features))"
            ],
            {
                cwd: __dirname,
                encoding: 'utf8'
            }
        );

        if (featureResult.error) {
            throw featureResult.error;
        }

        if (featureResult.status !== 0) {
            throw new Error(featureResult.stderr);
        }

        const mentalFeatures = JSON.parse(
            featureResult.stdout.trim()
        );

        const mental = Object.fromEntries(
            mentalFeatures.map(feature => [feature, 0])
        );

        // Datos del paciente ficticio
        const patient = {

            codigo_paciente: 'PAC-001',

            datos: {

                diabetes: {
                    HighBP: 0,
                    HighChol: 0,
                    CholCheck: 1,
                    BMI: 23,
                    Smoker: 0,
                    Stroke: 0,
                    HeartDiseaseorAttack: 0,
                    PhysActivity: 1,
                    Fruits: 1,
                    Veggies: 1,
                    HvyAlcoholConsump: 0,
                    AnyHealthcare: 1,
                    NoDocbcCost: 0,
                    GenHlth: 1,
                    MentHlth: 0,
                    PhysHlth: 0,
                    DiffWalk: 0,
                    Sex: 1,
                    Age: 2,
                    Education: 6,
                    Income: 7
                },

                lifestyle: {
                    "Sleep Duration": 8,
                    "Quality of Sleep": 9,
                    "Physical Activity Level": 75,
                    "Stress Level": 3,
                    "Daily Steps": 9000
                },

                mental: mental
            }
        };
        
        // Permitir probar la modalidad basica
        const basicMode = process.argv.includes('--basic');

        if (basicMode) {

            delete patient.datos.mental;

            patient.codigo_paciente = 'PAC-BASICA';

        } else {

            patient.codigo_paciente = 'PAC-COMPLETA';
        }

        console.log('Enviando peticion al servidor...');

        const response = await fetch(
            'http://127.0.0.1:3000/api/predict',
            {
                method: 'POST',

                headers: {
                    'Content-Type': 'application/json'
                },

                body: JSON.stringify(patient)
            }
        );

        const result = await response.json();

        console.log('Codigo HTTP:', response.status);
        console.log(JSON.stringify(result, null, 4));

        if (!response.ok) {
            throw new Error(result.mensaje);
        }

        console.log('Prueba completada correctamente');

    } catch (error) {

        console.error('Error:', error.message);
        process.exitCode = 1;

    }
}

testAPI();
