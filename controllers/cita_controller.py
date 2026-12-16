from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from controllers.auth_controller import login_required

citas_bp = Blueprint(
    "citas",
    __name__,
    url_prefix="/citas"
)


@citas_bp.route("/")
@login_required
def listado():

    return render_template(
        "agenda/listado.html"
    )