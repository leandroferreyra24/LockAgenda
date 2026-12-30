-- ======================================
-- TABLA PERFILES
-- ======================================

CREATE TABLE IF NOT EXISTS perfiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL UNIQUE,
    descripcion TEXT,
    activo INTEGER NOT NULL DEFAULT 1
        CHECK (activo IN (0, 1))   
);

-- ======================================
-- TABLA USUARIOS
-- ======================================

CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    apellido TEXT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    perfil_id INTEGER NOT NULL,
    activo INTEGER NOT NULL DEFAULT 1,
    fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (perfil_id)
        REFERENCES perfiles(id)
);

-- ======================================
-- TABLA EMPRESA
-- ======================================

CREATE TABLE IF NOT EXISTS empresa (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    razon_social TEXT NOT NULL,
    identificacion_fiscal TEXT UNIQUE,
    direccion TEXT,
    telefono TEXT,
    email TEXT,
    logo TEXT
);

-- ======================================
-- TABLA CLIENTES
-- ======================================

CREATE TABLE IF NOT EXISTS clientes (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    nombre TEXT NOT NULL,

    telefono TEXT NOT NULL,

    email TEXT NOT NULL UNIQUE,

    direccion TEXT,

    observaciones TEXT,

    activo INTEGER NOT NULL DEFAULT 1
        CHECK (activo IN (0, 1)),

    fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP

);


-- ======================================
-- TABLA CATEGORIAS
-- ======================================

CREATE TABLE IF NOT EXISTS categorias (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    nombre TEXT NOT NULL UNIQUE,

    descripcion TEXT,

    activo INTEGER NOT NULL DEFAULT 1
        CHECK (activo IN (0, 1))

);


-- ======================================
-- TABLA INSUMOS
-- ======================================

CREATE TABLE IF NOT EXISTS insumos (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    nombre TEXT NOT NULL,

    descripcion TEXT,

    categoria_id INTEGER NOT NULL,

    precio REAL NOT NULL DEFAULT 0
        CHECK (precio >= 0),

    stock_actual INTEGER NOT NULL DEFAULT 0
        CHECK (stock_actual >= 0),

    stock_reservado INTEGER NOT NULL DEFAULT 0
        CHECK (stock_reservado >= 0),

    stock_minimo INTEGER NOT NULL DEFAULT 0
        CHECK (stock_minimo >= 0),

    activo INTEGER NOT NULL DEFAULT 1
        CHECK (activo IN (0, 1)),

    FOREIGN KEY (categoria_id)
        REFERENCES categorias(id)

);


-- ======================================
-- TABLA MOVIMIENTOS
-- ======================================

CREATE TABLE IF NOT EXISTS movimientos (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    insumo_id INTEGER NOT NULL,

    usuario_id INTEGER,

    tipo TEXT NOT NULL CHECK (
        tipo IN ('ENTRADA', 'AJUSTE', 'SALIDA', 'RESERVA')
    ),

    cantidad INTEGER NOT NULL CHECK (cantidad != 0),

    stock_anterior INTEGER NOT NULL,

    stock_nuevo INTEGER NOT NULL,

    motivo TEXT,

    fecha TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (insumo_id)
        REFERENCES insumos(id),

    FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)

);


-- ======================================
-- TABLA SERVICIOS
-- ======================================

CREATE TABLE IF NOT EXISTS servicios (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    nombre TEXT NOT NULL UNIQUE,

    descripcion TEXT,

    tarifa REAL NOT NULL CHECK (tarifa >= 0) default 0,

    activo INTEGER NOT NULL DEFAULT 1
        CHECK (activo IN (0, 1)),

    fecha_creacion TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP

);


-- ======================================
-- TABLA CITAS
-- ======================================

CREATE TABLE IF NOT EXISTS citas (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    cliente_id INTEGER NOT NULL,

    servicio_id INTEGER NOT NULL,

    usuario_id INTEGER NOT NULL,

    fecha TEXT NOT NULL,

    hora TEXT NOT NULL,

    duracion_minutos INTEGER NOT NULL DEFAULT 60,

    descripcion TEXT,

    estado TEXT NOT NULL DEFAULT 'CONFIRMADA',

    fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,

    fecha_finalizacion TEXT,

    FOREIGN KEY (cliente_id)
        REFERENCES clientes(id),

    FOREIGN KEY (servicio_id)
        REFERENCES servicios(id),

    FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id),

    CHECK (
        estado IN (
            'CONFIRMADA',
            'CANCELADA',
            'FINALIZADA'
        )
    ),

    CHECK (duracion_minutos > 0),

    UNIQUE (usuario_id, fecha, hora)
);

-- ======================================
-- TABLA CITA_INSUMOS
-- ======================================


CREATE TABLE IF NOT EXISTS cita_insumos (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    cita_id INTEGER NOT NULL,

    insumo_id INTEGER NOT NULL,

    cantidad INTEGER NOT NULL,

    FOREIGN KEY (cita_id)
        REFERENCES citas(id),

    FOREIGN KEY (insumo_id)
        REFERENCES insumos(id),

    CHECK (cantidad > 0),

    UNIQUE (cita_id, insumo_id)
);

-- ======================================
-- INDICES
-- ======================================

CREATE INDEX IF NOT EXISTS idx_clientes_nombre
ON clientes(nombre);

CREATE INDEX IF NOT EXISTS idx_insumos_categoria
ON insumos(categoria_id);

CREATE INDEX IF NOT EXISTS idx_movimientos_insumo
ON movimientos(insumo_id);

CREATE INDEX IF NOT EXISTS idx_movimientos_fecha
ON movimientos(fecha);

CREATE INDEX IF NOT EXISTS idx_servicios_nombre
ON servicios(nombre);

CREATE INDEX IF NOT EXISTS idx_citas_fecha
ON citas(fecha);

CREATE INDEX IF NOT EXISTS idx_citas_usuario_fecha
ON citas(usuario_id, fecha);

CREATE INDEX IF NOT EXISTS idx_cita_insumos_cita
ON cita_insumos(cita_id);