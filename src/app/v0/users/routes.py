import sqlalchemy as sa
from apifairy import authenticate, body, other_responses, response
from flask import Blueprint, request

from app import db
from app.models import Users

from ..auth.auth import token_auth
from ..decorators import paginated_response
from ..schemas import EmptySchema
from .schemas import UserSchema

users = Blueprint("users", __name__)
single_schema = UserSchema(
    exclude=("password", "password_old", "password_hash", "role_id")
)
collection_schema = UserSchema(
    many=True, exclude=("password", "password_old", "password_hash", "role_id")
)
update_schema = UserSchema(only=("role_id",))
ResourceModel = Users

# Todo: Add Examples


@users.get("/<int:id>")  # type: ignore
@authenticate(token_auth, role="admin")
@response(single_schema)
@other_responses({401: "Authentication needed", 404: "User not found"})
def get_by_id(id):
    """Get User by id"""
    return db.get_or_404(ResourceModel, id)


@users.get("/")  # type: ignore
@authenticate(token_auth, role="admin")
@paginated_response(collection_schema, ResourceModel.user_id)
@other_responses({401: "Authentication needed", 403: "Access Denied"})
def get_collection():
    """Get a collection of Users"""
    return sa.select(ResourceModel)


@users.patch("/<int:id>/roles")  # type: ignore
@authenticate(token_auth, role="admin")
@body(update_schema)
@response(single_schema)
@other_responses(
    {
        400: "Invalid request body",
        401: "Authentication needed",
        403: "Access Denied",
        404: "User not found",
    }
)
def update_role(user, id):
    """Update the Role of a User"""
    resource = db.get_or_404(ResourceModel, id)
    update_schema.load(request.json, instance=resource)
    db.session.commit()
    return resource


@users.delete("/<int:id>")  # type: ignore
@authenticate(token_auth, role="admin")
@response(EmptySchema, 204)
@other_responses(
    {401: "Authentication needed", 403: "Access Denied", 404: "User not found"}
)
def delete(id):
    """Delete a User"""
    db.get_or_404(ResourceModel, id)
    db.session.execute(sa.delete(ResourceModel).where(ResourceModel.user_id == id))
    db.session.commit()
