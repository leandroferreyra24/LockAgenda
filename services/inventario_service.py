from database import get_db


def registrar_movimiento(
    insumo_id,
    usuario_id,
    tipo,
    cantidad,
    motivo
):

    db = get_db()

    if tipo not in ("ENTRADA", "AJUSTE"):
        raise ValueError("Tipo de movimiento no válido.")

    if not isinstance(cantidad, int) or isinstance(cantidad, bool):
        raise ValueError("La cantidad debe ser un número entero.")

    if cantidad == 0:
        raise ValueError("La cantidad no puede ser cero.")

    if tipo == "ENTRADA" and cantidad < 0:
        raise ValueError("Una entrada debe ser positiva.")

    try:

        db.execute("BEGIN IMMEDIATE")

        insumo = db.execute("""
            SELECT *
            FROM insumos
            WHERE id = ?
              AND activo = 1
        """, (insumo_id,)).fetchone()

        if insumo is None:
            raise ValueError("El insumo no existe o está inactivo.")

        stock_anterior = insumo["stock_actual"]

        stock_reservado = insumo["stock_reservado"]

        stock_nuevo = stock_anterior + cantidad

        if stock_nuevo < 0:
            raise ValueError("No existe suficiente stock.")

        if stock_nuevo < stock_reservado:
            raise ValueError(
                "El nuevo stock no puede ser inferior al stock reservado."
            )

        db.execute("""
            UPDATE insumos
            SET stock_actual = ?
            WHERE id = ?
        """, (
            stock_nuevo,
            insumo_id
        ))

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
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            insumo_id,
            usuario_id,
            tipo,
            cantidad,
            stock_anterior,
            stock_nuevo,
            motivo
        ))

        db.commit()

        return stock_nuevo

    except Exception:

        db.rollback()

        raise