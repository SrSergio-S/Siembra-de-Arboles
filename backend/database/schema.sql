-- =====================================================================
--  Proyecto: Siembra de Árboles
--  Archivo : schema.sql
--  Motor   : MySQL 8.x (compatible con MariaDB 10.6+)
--  Descripción:
--      Crea la base de datos y todas las tablas de la aplicación.
--      Se puede ejecutar desde MySQL Workbench, phpMyAdmin o con el
--      script  python scripts/inicializar_bd.py
-- =====================================================================

CREATE DATABASE IF NOT EXISTS siembra_arboles
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE siembra_arboles;

-- ---------------------------------------------------------------------
-- Usuarios de la aplicación (administradores y voluntarios).
-- La contraseña NUNCA se guarda en texto plano, solo su hash.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS usuarios (
    id               INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre           VARCHAR(100)  NOT NULL,
    correo           VARCHAR(150)  NOT NULL,
    contrasena_hash  VARCHAR(255)  NOT NULL,
    rol              ENUM('admin', 'voluntario') NOT NULL DEFAULT 'voluntario',
    creado_en        TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uq_usuarios_correo UNIQUE (correo)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- Catálogo de especies de árboles que se pueden sembrar.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS especies (
    id                 INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre_comun       VARCHAR(100)  NOT NULL,
    nombre_cientifico  VARCHAR(150)  NULL,
    descripcion        TEXT          NULL,
    altura_maxima_m    DECIMAL(5, 2) NULL,
    CONSTRAINT uq_especies_nombre_comun UNIQUE (nombre_comun)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- Zonas geográficas donde se realizan las siembras.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS zonas (
    id           INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre       VARCHAR(100)   NOT NULL,
    municipio    VARCHAR(100)   NOT NULL,
    latitud      DECIMAL(9, 6)  NULL,
    longitud     DECIMAL(9, 6)  NULL,
    descripcion  TEXT           NULL
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- Jornadas (eventos) de siembra organizadas en una zona.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS jornadas (
    id              INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    nombre          VARCHAR(150)  NOT NULL,
    fecha           DATE          NOT NULL,
    zona_id         INT UNSIGNED  NOT NULL,
    responsable_id  INT UNSIGNED  NOT NULL,
    descripcion     TEXT          NULL,
    CONSTRAINT fk_jornadas_zona
        FOREIGN KEY (zona_id) REFERENCES zonas (id),
    CONSTRAINT fk_jornadas_responsable
        FOREIGN KEY (responsable_id) REFERENCES usuarios (id)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- Cada árbol sembrado, con su ubicación y estado actual.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS arboles (
    id             INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    especie_id     INT UNSIGNED   NOT NULL,
    zona_id        INT UNSIGNED   NOT NULL,
    jornada_id     INT UNSIGNED   NULL,
    sembrado_por   INT UNSIGNED   NOT NULL,
    fecha_siembra  DATE           NOT NULL,
    latitud        DECIMAL(9, 6)  NULL,
    longitud       DECIMAL(9, 6)  NULL,
    estado         ENUM('sembrado', 'creciendo', 'enfermo', 'muerto')
                   NOT NULL DEFAULT 'sembrado',
    notas          TEXT           NULL,
    CONSTRAINT fk_arboles_especie
        FOREIGN KEY (especie_id) REFERENCES especies (id),
    CONSTRAINT fk_arboles_zona
        FOREIGN KEY (zona_id) REFERENCES zonas (id),
    CONSTRAINT fk_arboles_jornada
        FOREIGN KEY (jornada_id) REFERENCES jornadas (id) ON DELETE SET NULL,
    CONSTRAINT fk_arboles_usuario
        FOREIGN KEY (sembrado_por) REFERENCES usuarios (id),
    INDEX idx_arboles_estado (estado)
) ENGINE = InnoDB;

-- ---------------------------------------------------------------------
-- Historial de seguimiento (visitas de control) de cada árbol.
-- ---------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS seguimientos (
    id             INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    arbol_id       INT UNSIGNED   NOT NULL,
    usuario_id     INT UNSIGNED   NOT NULL,
    fecha          DATE           NOT NULL,
    estado         ENUM('sembrado', 'creciendo', 'enfermo', 'muerto') NOT NULL,
    altura_cm      DECIMAL(6, 2)  NULL,
    observaciones  TEXT           NULL,
    CONSTRAINT fk_seguimientos_arbol
        FOREIGN KEY (arbol_id) REFERENCES arboles (id) ON DELETE CASCADE,
    CONSTRAINT fk_seguimientos_usuario
        FOREIGN KEY (usuario_id) REFERENCES usuarios (id)
) ENGINE = InnoDB;
