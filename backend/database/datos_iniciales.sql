-- =====================================================================
--  Datos iniciales (catálogos) para empezar a usar la aplicación.
--  Ejecutar DESPUÉS de schema.sql. Es seguro ejecutarlo varias veces.
--  Los usuarios NO se crean aquí: se registran desde la app para que
--  su contraseña quede correctamente cifrada.
-- =====================================================================

USE siembra_arboles;

INSERT IGNORE INTO especies (nombre_comun, nombre_cientifico, descripcion, altura_maxima_m) VALUES
    ('Guayacán amarillo', 'Handroanthus chrysanthus', 'Árbol nativo de flores amarillas.', 20.00),
    ('Ceiba',             'Ceiba pentandra',          'Árbol de gran tamaño y raíces tabulares.', 60.00),
    ('Roble andino',      'Quercus humboldtii',       'Especie nativa de bosques de montaña.', 25.00),
    ('Cedro',             'Cedrela odorata',          'Madera aromática, especie amenazada.', 35.00),
    ('Samán',             'Samanea saman',            'Copa amplia, ideal para sombra.', 25.00);
