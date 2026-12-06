from flask import Blueprint, jsonify
from marshmallow import ValidationError

from app import db

error_handlers = Blueprint("errors", __name__)


@error_handlers.app_errorhandler(ValidationError)
@error_handlers.app_errorhandler(400)
def bad_request(error):
    # return render_template("errors/400.html"), 400
    return jsonify({"messages": ""}), 400


@error_handlers.app_errorhandler(401)
def unauthorized(error):
    return jsonify({"messages": ""}), 401


@error_handlers.app_errorhandler(403)
def forbidden(error):
    # return render_template("errors/403.html"), 403
    return jsonify({"messages": ""}), 403


@error_handlers.app_errorhandler(404)
def page_not_found(error):
    # return render_template("errors/404.html"), 404
    return jsonify({"messages": ""}), 404


@error_handlers.app_errorhandler(409)
def conflict(error):
    # return render_template("errors/404.html"), 404
    return jsonify({"messages": ""}), 409


@error_handlers.app_errorhandler(500)
def internal_error(error):
    db.session.rollback()
    # return render_template("errors/500.html"), 500
    return jsonify({"messages": ""}), 500
