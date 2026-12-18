const path=require('path');

const express=require('express');
const pool=require('./backend/config/db');

const predictionRoutes= require(
    './backend/routes/prediction.routes'
);

const app=express();
const PORT=process.env.PORT || 3000;

// Permitir la recepcion de datos JSON
app.use(express.json());
app.use(express.static(path.join(__dirname, 'frontend')));

// Endpoint principal
app.get('/api/status', (req, res) => {
    res.json({
        estado: 'Correcto',
        mensaje: 'Servidor del sistema hibrido operativo'
    });

});

// Comprobar conexion con MySQL
app.get('/api/health', async (req, res) => {
    try {
        await pool.query('SELECT 1');
        res.json({
            servidor: 'Operativo',
            base_de_datos: 'Conectada'
        });

    } catch (error) {

        res.status(500).json({
            servidor: 'Operativo',
            base_de_datos: 'Error de conexion'
        });

    }
});

// Rutas de prediccion
app.use('/api', predictionRoutes);

// Iniciar servidor
app.listen(PORT, '127.0.0.1', () => {
    console.log(
        `Servidor iniciado en http://localhost:${PORT}`
    );

});
