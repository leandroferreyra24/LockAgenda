from datetime import datetime, timedelta


def comprobar_solapamiento(
    db,
    usuario_id,
    fecha,
    hora,
    duracion_minutos,
    excluir_cita_id=None
):

    nuevo_inicio = datetime.strptime(
        f"{fecha} {hora}",
        "%Y-%m-%d %H:%M"
    )

    nuevo_fin = nuevo_inicio + timedelta(
        minutes=duracion_minutos
    )

    consulta = """
        SELECT id, hora, duracion_minutos
        FROM citas
        WHERE usuario_id = ?
          AND fecha = ?
          AND estado = 'CONFIRMADA'
    """

    parametros = [usuario_id, fecha]

    if excluir_cita_id is not None:

        consulta += " AND id != ?"

        parametros.append(excluir_cita_id)

    citas = db.execute(
        consulta,
        parametros
    ).fetchall()

    for cita in citas:

        inicio_existente = datetime.strptime(
            f"{fecha} {cita['hora']}",
            "%Y-%m-%d %H:%M"
        )

        fin_existente = inicio_existente + timedelta(
            minutes=cita["duracion_minutos"]
        )

        if (
            nuevo_inicio < fin_existente
            and nuevo_fin > inicio_existente
        ):

            return False

    return True