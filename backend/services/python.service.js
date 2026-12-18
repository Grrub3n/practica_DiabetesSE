const {spawn}=require('child_process');
const path=require('path');

// Rutas del proyecto y de Python
const ROOT_DIR=path.resolve(__dirname, '../..');
const PYTHON_PATH=process.env.PYTHON_PATH || path.join(ROOT_DIR, '.venv', ...(process.platform==='win32' ? ['Scripts', 'python.exe'] : ['bin', 'python']));
const SCRIPT_PATH=path.join(ROOT_DIR, 'machine_learning', 'predict_hybrid.py');

// Ejecutar el predictor híbrido
function predictHybrid(data) {
    return new Promise((resolve, reject) => {
        const python=spawn(PYTHON_PATH, [SCRIPT_PATH, JSON.stringify(data)], {
            cwd: ROOT_DIR,
            env: {
                ...process.env,
                PYTHONIOENCODING: 'utf-8'
            }
        });

        let output='';
        let errors='';

        const timeout=setTimeout(() => {
            python.kill();
            reject(new Error('Tiempo de prediccion agotado'));
        }, 60000);

        python.stdout.setEncoding('utf8');
        python.stderr.setEncoding('utf8');

        python.stdout.on('data', data => {
            output+=data;
        });

        python.stderr.on('data', data => {
            errors+=data;
        });

        python.on('error', error => {
            clearTimeout(timeout);
            reject(error);
        });

        // Recibir la respuesta de Python
        python.on('close', code => {
            clearTimeout(timeout);

            if (code!==0) {
                reject(new Error(errors || output || `Error de Python: ${code}`));
                return;
            }

            try {
                const result=JSON.parse(output.trim());

                if (result.error) {
                    reject(new Error(result.error));
                    return;
                }

                resolve(result);

            } catch (error) {
                reject(new Error('Respuesta de Python no valida: ' + output));
            }
        });
    });
}

module.exports={predictHybrid};