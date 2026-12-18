const pool = require('./backend/config/db');

async function testConnection() {
    try {
        const [rows] = await pool.query(
            'SELECT DATABASE() AS base_de_datos'
        );

        console.log('Conexion con MySQL correcta');
        console.log('Base de datos:', rows[0].base_de_datos);

        const [tables] = await pool.query('SHOW TABLES');

        console.log('Tablas disponibles:');
        console.table(tables);

    } catch (error) {
        console.error('Error de conexion:', error.message);
    } finally {
        await pool.end();
    }
}

testConnection();