import sqlalchemy as sa
from apifairy import authenticate, body, other_responses, response
from flask import Blueprint, abort, request

from app import db
from app.models import Pets, Users

from ..auth.auth import token_auth
from ..schemas import EmptySchema
from .schemas import PetSchema

pets = Blueprint("pets", __name__)
single_schema = PetSchema(exclude=("image",))
collection_schema = PetSchema(many=True)
ResourceModel = Pets


@pets.get("/<int:id>")  # type: ignore
@authenticate(token_auth)
@response(single_schema)
@other_responses({404: "Pet not found"})
def get_by_id(id):
    """Returns a Pets object requested by id"""
    return db.get_or_404(ResourceModel, id)


@pets.get("/")  # type: ignore
@authenticate(token_auth)
@response(collection_schema)
def get_collection():
    """Return a collection of Pets objects if present"""
    return db.session.scalars(sa.select(ResourceModel)).all()


@pets.post("/")  # type: ignore
@authenticate(token_auth)
@body(single_schema)
@response(single_schema, 201)
@other_responses({400: "Invalid request body", 401: "Authentication needed"})
def create(args):
    """Creates and saves a new Pets Object"""
    user = token_auth.current_user()
    if user:
        args["owner_id"] = user.user_id
        resource = ResourceModel(**args)
        db.session.add(resource)
        db.session.commit()
        return resource
    abort(401)


@pets.put("/<int:id>")  # type: ignore
@authenticate(token_auth)
@body(single_schema)
@response(single_schema)
@other_responses(
    {400: "Invalid request body", 403: "Access denied", 404: "Pet not found"}
)
def update(args, id):
    user: Users | None = token_auth.current_user()
    resource = db.get_or_404(ResourceModel, id)
    if resource.owned != user:
        abort(403)
    single_schema.load(request.json, instance=resource)
    db.session.commit()
    return resource


@pets.delete("/<int:id>")  # type: ignore
@authenticate(token_auth)
@response(EmptySchema, 204)
@other_responses({403: "Access denied", 404: "Pet not found"})
def delete(id):
    user: Users | None = token_auth.current_user()
    resource = db.get_or_404(ResourceModel, id)
    if resource.owned != user:
        abort(403)
    db.session.execute(sa.delete(ResourceModel).where(ResourceModel.pet_id == id))
    db.session.commit()


@pets.patch("/<int:id>/borrow")  # type: ignore
@authenticate(token_auth)
@response(single_schema)
@other_responses(
    {400: "Invalid request body", 403: "Access denied", 404: "Pet not found"}
)
def borrow(id):
    user: Users | None = token_auth.current_user()
    resource = db.get_or_404(ResourceModel, id)
    if resource.owned == user:
        abort(403)
    if not user or resource.borrowed:
        abort(400)
    resource.borrowed = user
    db.session.commit()
    return resource


@pets.patch("/<int:id>/return")  # type: ignore
@authenticate(token_auth)
@response(single_schema)
@other_responses(
    {400: "Invalid request body", 403: "Access denied", 404: "Pet not found"}
)
def return_pet(id):
    user: Users | None = token_auth.current_user()
    resource = db.get_or_404(ResourceModel, id)
    if resource.borrowed != user:
        abort(403)
    resource.borrowed = None
    db.session.commit()
    return resource
