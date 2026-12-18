const yesNo=[[0, 'No'], [1, 'Sí']];

const diabetesFields = [
    { name: 'Age', label: 'Edad', options: [
        [1, '18-24 años'],
        [2, '25-29 años'],
        [3, '30-34 años'],
        [4, '35-39 años'],
        [5, '40-44 años'],
        [6, '45-49 años'],
        [7, '50-54 años'],
        [8, '55-59 años'],
        [9, '60-64 años'],
        [10, '65-69 años'],
        [11, '70-74 años'],
        [12, '75-79 años'],
        [13, '80 años o más']
    ]},
    { name: 'Sex', label: 'Sexo registrado', options: [[0, 'Femenino'], [1, 'Masculino']] },
    { name: 'BMI', label: 'Índice de masa corporal (IMC)', min: 12, max: 98, step: 1 },
    { name: 'HighBP', label: '¿Tiene hipertensión arterial?', options: yesNo },
    { name: 'HighChol', label: '¿Tiene el colesterol elevado?', options: yesNo },
    { name: 'CholCheck', label: '¿Se ha realizado un control de colesterol en los últimos 5 años?', options: yesNo },
    { name: 'Smoker', label: '¿Ha fumado al menos 100 cigarrillos a lo largo de su vida?', options: yesNo },
    { name: 'Stroke', label: '¿Ha sufrido algún ictus?', options: yesNo },
    { name: 'HeartDiseaseorAttack', label: '¿Tiene antecedentes de cardiopatía coronaria o infarto?', options: yesNo },
    { name: 'PhysActivity', label: '¿Ha realizado actividad física fuera del trabajo durante los últimos 30 días?', options: yesNo },
    { name: 'Fruits', label: '¿Consume fruta al menos una vez al día?', options: yesNo },
    { name: 'Veggies', label: '¿Consume verduras al menos una vez al día?', options: yesNo },
    { name: 'HvyAlcoholConsump', label: '¿Consume más de 14 bebidas alcohólicas semanales si es hombre, o más de 7 si es mujer?', options: yesNo },
    { name: 'AnyHealthcare', label: '¿Dispone de cobertura sanitaria?', options: yesNo },
    { name: 'NoDocbcCost', label: '¿Ha evitado acudir al médico por motivos económicos durante los últimos 12 meses?', options: yesNo },
    { name: 'GenHlth', label: '¿Cómo considera su estado general de salud?', options: [
        [1, 'Excelente'],
        [2, 'Muy bueno'],
        [3, 'Bueno'],
        [4, 'Regular'],
        [5, 'Malo']
    ]},
    { name: 'MentHlth', label: 'Días con mala salud mental durante los últimos 30 días', min: 0, max: 30, step: 1 },
    { name: 'PhysHlth', label: 'Días con mala salud física durante los últimos 30 días', min: 0, max: 30, step: 1 },
    { name: 'DiffWalk', label: '¿Tiene dificultades importantes para caminar o subir escaleras?', options: yesNo },
    { name: 'Education', label: 'Nivel educativo alcanzado', options: [
        [1, 'Sin estudios o educación infantil'],
        [2, 'Educación primaria'],
        [3, 'Educación Secundaria Obligatoria (ESO)'],
        [4, 'Bachillerato o FP de Grado Medio'],
        [5, 'FP de Grado Superior o estudios universitarios incompletos'],
        [6, 'Grado universitario, licenciatura, máster o doctorado']
    ]},
    { name: 'Income', label: 'Ingresos anuales del hogar (USD)', options: [
        [1, 'Menos de 10.000'],
        [2, '10.000-14.999'],
        [3, '15.000-19.999'],
        [4, '20.000-24.999'],
        [5, '25.000-34.999'],
        [6, '35.000-49.999'],
        [7, '50.000-74.999'],
        [8, '75.000 o más']
    ]}
];

const lifestyleFields = [
    { name: 'Sleep Duration', label: 'Horas de sueño diarias', min: 0, max: 24, step: 0.1 },
    { name: 'Quality of Sleep', label: 'Calidad del sueño (1-10)', min: 1, max: 10, step: 1 },
    { name: 'Physical Activity Level', label: 'Minutos diarios de actividad física', min: 0, max: 1440, step: 1 },
    { name: 'Stress Level', label: 'Nivel de estrés (1-10)', min: 1, max: 10, step: 1 },
    { name: 'Daily Steps', label: 'Número de pasos diarios', min: 0, max: 100000, step: 1 }
];

const mentalQuestions = [
    ['irritability', 'Irritabilidad'],
    ['low_self-esteem', 'Baja autoestima'],
    ['feeling_of_worthless', 'Sentimientos de inutilidad o falta de valor personal'],
    ['fatigue', 'Fatiga o cansancio'],
    ['loss_of_interest', 'Pérdida de interés en actividades habituales'],
    ['muscle_tension', 'Tensión muscular'],
    ['difficulty_making_decisions', 'Dificultad para tomar decisiones'],
    ['depressed_mood_most_of_the_way', 'Estado de ánimo deprimido durante gran parte del tiempo'],
    ['significant_distress_in_daily_life', 'Malestar significativo en la vida cotidiana'],
    ['restlessness', 'Inquietud'],
    ['overthinking', 'Pensamientos excesivos o repetitivos'],
    ['poor_appetite', 'Falta de apetito'],
    ['headache', 'Dolores de cabeza'],
    ['excessive_fear_of_embarrassment', 'Miedo excesivo a pasar vergüenza'],
    ['sleep_disturbance', 'Alteración del sueño'],
    ['sleep_disturbances', 'Alteraciones del sueño'],
    ['physical_symptoms_in_social_settings', 'Síntomas físicos en situaciones sociales'],
    ['chronic_low_mood', 'Estado de ánimo bajo persistente'],
    ['changes_in_weight', 'Cambios de peso'],
    ['low_energy', 'Falta de energía'],
    ['thoughts_of_death', 'Pensamientos relacionados con la muerte'],
    ['avoidance_of_social_activity', 'Evitación de actividades sociales'],
    ['stomachaches', 'Dolores de estómago'],
    ['feeling_on_edge', 'Sensación de estar constantemente en alerta'],
    ['mind_going_blank', 'Sensación de quedarse con la mente en blanco'],
    ['avoid_eating_in_public', 'Evitación de comer en público'],
    ['difficulty_making_eye_contact', 'Dificultad para mantener el contacto visual'],
    ['fear_of_being_alone', 'Miedo a estar solo'],
    ['low_mood', 'Estado de ánimo bajo'],
    ['retardation', 'Enlentecimiento psicomotor']
];

const mentalFields = mentalQuestions.map(([name, label]) => ({
    name: name,
    label: label,
    options: yesNo
}));

// Generar los campos del formulario
function renderFields(containerId, fields, prefix) {
    const container = document.getElementById(containerId);

    fields.forEach(field => {
        const group = document.createElement('div');
        group.className = 'form-group';
        const id = `${prefix}-${field.name}`;

        const label = document.createElement('label');
        label.htmlFor = id;
        label.textContent = field.label;

        let input;

        if (field.options) {
            input = document.createElement('select');

            const placeholder = document.createElement('option');
            placeholder.value = '';
            placeholder.textContent = 'Seleccione una opción';
            placeholder.disabled = true;
            placeholder.selected = true;
            input.appendChild(placeholder);

            field.options.forEach(([value, text]) => {
                const option = document.createElement('option');
                option.value = value;
                option.textContent = text;
                input.appendChild(option);
            });
        } else {
            input = document.createElement('input');
            input.type = 'number';
            input.min = field.min;
            input.max = field.max;
            input.step = field.step;
            input.placeholder = `${field.min} - ${field.max}`;
        }

        input.id = id;
        input.name = field.name;
        input.required = true;

        group.appendChild(label);
        group.appendChild(input);
        container.appendChild(group);
    });
}

renderFields('diabetes-fields', diabetesFields, 'diabetes');
renderFields('lifestyle-fields', lifestyleFields, 'lifestyle');
renderFields('mental-fields', mentalFields, 'mental');

// Salud mental opcional
const mentalContainer = document.getElementById('mental-fields');
const mentalModeOptions = document.querySelectorAll('input[name="mental-mode"]');

function includeMental() {
    return document.querySelector('input[name="mental-mode"]:checked').value === 'complete';
}

function updateMentalFields() {
    const enabled = includeMental();
    mentalContainer.hidden = !enabled;

    const fields = mentalContainer.querySelectorAll('input, select');

    fields.forEach(field => {
        field.disabled = !enabled;
        field.required = enabled;
    });
}

mentalModeOptions.forEach(option => {
    option.addEventListener('change', updateMentalFields);
});

updateMentalFields();

const form = document.getElementById('evaluation-form');
const previousBtn = document.getElementById('previous-btn');
const nextBtn = document.getElementById('next-btn');
const submitBtn = document.getElementById('submit-btn');
const progressBar = document.getElementById('progress-bar');
const message = document.getElementById('form-message');
const steps = document.querySelectorAll('.form-step');
const indicators = document.querySelectorAll('.step');
const patientCodeInput = document.getElementById('patient-code');

let currentStep = 0;

// Mostrar el paso actual
function showStep() {
    steps.forEach((step, index) => {
        step.hidden = index !== currentStep;
    });

    indicators.forEach((indicator, index) => {
        indicator.classList.toggle('active', index === currentStep);
        indicator.classList.toggle('completed', index < currentStep);
    });

    progressBar.style.width = `${((currentStep + 1) / steps.length) * 100}%`;
    previousBtn.hidden = currentStep === 0;
    nextBtn.hidden = currentStep === steps.length - 1;
    submitBtn.hidden = currentStep !== steps.length - 1;
    message.textContent = '';
}

function validateStep(index) {
    const patientCode = patientCodeInput.value.trim();

    if (!patientCode || patientCode.length > 50) {
        patientCodeInput.focus();
        message.textContent = 'Introduzca un código de paciente válido (1-50 caracteres).';
        return false;
    }

    if (index === 2 && !includeMental()) {
        return true;
    }

    const fields = steps[index].querySelectorAll('input, select');

    for (const field of fields) {
        if (!field.checkValidity()) {
            field.reportValidity();
            return false;
        }
    }

    return true;
}

nextBtn.addEventListener('click', () => {
    if (!validateStep(currentStep)) {
        return;
    }

    if (currentStep < steps.length - 1) {
        currentStep++;
        showStep();
        window.scrollTo({top: 0, behavior: 'smooth'});
    }
});

previousBtn.addEventListener('click', () => {
    if (currentStep > 0) {
        currentStep--;
        showStep();
        window.scrollTo({top: 0, behavior: 'smooth'});
    }
});

// Recoger los datos del formulario
function collectFields(fields, prefix) {
    const data = {};

    fields.forEach(field => {
        const input = document.getElementById(`${prefix}-${field.name}`);
        data[field.name] = Number(input.value);
    });

    return data;
}

form.noValidate = true;

// Enviar la evaluación
form.addEventListener('submit', async event => {
    event.preventDefault();

    for (let i = 0; i < steps.length; i++) {
        currentStep = i;
        showStep();

        if (!validateStep(i)) {
            return;
        }
    }

    const patientCode = patientCodeInput.value.trim();

    const data = {
        diabetes: collectFields(diabetesFields, 'diabetes'),
        lifestyle: collectFields(lifestyleFields, 'lifestyle')
    };

    if (includeMental()) {
        data.mental = collectFields(mentalFields, 'mental');
    }

    submitBtn.disabled = true;
    previousBtn.disabled = true;
    nextBtn.disabled = true;

    const controls = form.querySelectorAll('input, select');

    controls.forEach(control => {
        control.disabled = true;
    });

    submitBtn.textContent = 'Calculando...';
    message.textContent = 'Procesando la evaluación. Espere unos segundos.';

    try {
        const result = await createPrediction(patientCode, data);

        sessionStorage.setItem('predictionResult', JSON.stringify(result));
        sessionStorage.setItem('patientCode', patientCode);

        window.location.href = `resultados.html?id=${result.id_prediccion}`;

    } catch (error) {
        message.textContent = `Error: ${error.message}`;

    } finally {
        submitBtn.disabled = false;
        previousBtn.disabled = false;
        nextBtn.disabled = false;

        controls.forEach(control => {
            control.disabled = false;
        });

        updateMentalFields();
        submitBtn.textContent = 'Calcular índice híbrido';
    }
});

showStep();