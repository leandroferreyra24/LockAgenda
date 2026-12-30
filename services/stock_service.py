
def descontar_insumos(db, cita_id, usuario_id):
    """
    Descuenta del stock real los insumos reservados para una cita.

    IMPORTANTE:
    - No ejecuta commit.
    - No ejecuta rollback.
    - La transacción la controla agenda_service.py.
    """

    asignaciones = db.execute("""
        SELECT
            ci.insumo_id,
            ci.cantidad,
            i.nombre,
            i.stock_actual,
            i.stock_reservado
        FROM cita_insumos ci
        INNER JOIN insumos i
            ON i.id = ci.insumo_id
        WHERE ci.cita_id = ?
    """, (cita_id,)).fetchall()

    for item in asignaciones:

        cantidad = item["cantidad"]
        insumo_id = item["insumo_id"]

        if item["stock_actual"] < cantidad:
            raise ValueError(
                f"Stock real insuficiente para '{item['nombre']}'."
            )

        if item["stock_reservado"] < cantidad:
            raise ValueError(
                f"La reserva de '{item['nombre']}' es insuficiente."
            )

        stock_anterior = item["stock_actual"]
        stock_nuevo = stock_anterior - cantidad

        resultado = db.execute("""
            UPDATE insumos
            SET
                stock_actual = stock_actual - ?,
                stock_reservado = stock_reservado - ?
            WHERE id = ?
              AND stock_actual >= ?
              AND stock_reservado >= ?
        """, (
            cantidad,
            cantidad,
            insumo_id,
            cantidad,
            cantidad
        ))

        if resultado.rowcount != 1:
            raise ValueError(
                f"No se pudo actualizar el stock de '{item['nombre']}'."
            )

        # Registrar el movimiento de salida.
        db.execute("""
            INSERT INTO movimientos (
                insumo_id,
                usuario_id,
                tipo,
                cantidad,
                stock_anterior,
                stock_nuevo,
                motivo
            )
            VALUES (?, ?, 'SALIDA', ?, ?, ?, ?)
        """, (
            insumo_id,
            usuario_id,
            cantidad,
            stock_anterior,
            stock_nuevo,
            f"Consumo de insumos de la cita #{cita_id}"
        ))
