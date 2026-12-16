def obtener_citas(db):

    return db.execute("""
        SELECT
            c.id,
            c.fecha,
            c.hora,
            c.estado,
            c.duracion_minutos,
            cl.nombre AS cliente,
            s.nombre AS servicio,
            u.email AS empleado

        FROM citas c

        JOIN clientes cl
            ON c.cliente_id = cl.id

        JOIN servicios s
            ON c.servicio_id = s.id

        JOIN usuarios u
            ON c.usuario_id = u.id

        ORDER BY c.fecha, c.hora
    """).fetchall()

def obtener_cita_por_id(db, cita_id):

    return db.execute("""
        SELECT *
        FROM citas
        WHERE id = ?
    """, (cita_id,)).fetchone()