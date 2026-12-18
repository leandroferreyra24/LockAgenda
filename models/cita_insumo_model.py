def asociar_insumos_cita(db, cita_id, insumos):
    """
    Guarda los insumos y cantidades asociados a una cita.
    No confirma la transacción: el servicio que coordina la operación
    es responsable de hacer commit o rollback.
    """
    for item in insumos:
        db.execute("""
            INSERT INTO cita_insumos (cita_id, insumo_id, cantidad)
            VALUES (?, ?, ?)
        """, (cita_id, item["insumo_id"], item["cantidad"]))


def obtener_insumos_cita(db, cita_id):
    """Devuelve los insumos asociados a una cita."""
    return db.execute("""
        SELECT
            ci.insumo_id,
            ci.cantidad,
            i.nombre,
            i.precio,
            i.stock_actual,
            i.stock_reservado,
            (i.stock_actual - i.stock_reservado) AS stock_disponible
        FROM cita_insumos ci
        INNER JOIN insumos i ON i.id = ci.insumo_id
        WHERE ci.cita_id = ?
        ORDER BY i.nombre
    """, (cita_id,)).fetchall()


def eliminar_asignaciones_cita(db, cita_id):
    """Elimina las relaciones de insumos de una cita."""
    db.execute("""
        DELETE FROM cita_insumos
        WHERE cita_id = ?
    """, (cita_id,))
