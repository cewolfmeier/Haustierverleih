import os

import sqlalchemy as sa
from apifairy import authenticate, body, other_responses, response
from flask import Blueprint, abort, current_app, request, send_from_directory

from app import db
from app.models import Pets, Users

from ..auth.auth import token_auth
from ..decorators import paginated_response
from ..schemas import EmptySchema, FileSchema
from .schemas import PetSchema

pets = Blueprint("pets", __name__)
single_schema = PetSchema(exclude=("image",))
create_update_schema = PetSchema(
    only=(
        "name",
        "description",
        "animal_type_id",
    )
)
collection_schema = PetSchema(many=True)
ResourceModel = Pets

# Todo: Add Examples


@pets.get("/<int:id>")  # type: ignore
@authenticate(token_auth)
@response(single_schema)
@other_responses({401: "Authentication needed", 404: "Pet not found"})
def get_by_id(id):
    """Get a Pets by id"""
    return db.get_or_404(ResourceModel, id)


@pets.get("/")  # type: ignore
@authenticate(token_auth)
@paginated_response(collection_schema, ResourceModel.pet_id)
@other_responses({401: "Authentication needed"})
def get_collection():
    """Get a collection of Pets"""
    return sa.select(ResourceModel)


@pets.post("/")  # type: ignore
@authenticate(token_auth)
@body(create_update_schema)
@response(single_schema, 201)
@other_responses({400: "Invalid request body", 401: "Authentication needed"})
def create(new_pet):
    """Creates new Pet"""
    user = token_auth.current_user()
    if user:
        new_pet.owner_id = user.user_id
        db.session.add(new_pet)
        db.session.commit()
        return new_pet
    abort(401)


@pets.put("/<int:id>")  # type: ignore
@authenticate(token_auth)
@body(create_update_schema)
@response(single_schema)
@other_responses(
    {
        400: "Invalid request body",
        401: "Authentication needed",
        403: "Access denied",
        404: "Pet not found",
    }
)
def update(args, id):
    """Update a Pet"""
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
@other_responses(
    {401: "Authentication needed", 403: "Access denied", 404: "Pet not found"}
)
def delete(id):
    """Delete a Pet"""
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
    {
        400: "Invalid request body",
        401: "Authentication needed",
        403: "Access denied",
        404: "Pet not found",
    }
)
def borrow(id):
    """Borrow a Pet"""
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
    {
        400: "Invalid request body",
        401: "Authentication needed",
        403: "Access denied",
        404: "Pet not found",
    }
)
def return_pet(id):
    """Return a borrowed Pet"""
    user: Users | None = token_auth.current_user()
    resource = db.get_or_404(ResourceModel, id)
    if resource.borrowed != user:
        abort(403)
    resource.borrowed = None
    db.session.commit()
    return resource


# Todo: profile-picture crud routes
@pets.put("/<int:id>/picture")  # type: ignore
@authenticate(token_auth)
@body(FileSchema, location="form")
@response(single_schema)
@other_responses(
    {
        400: "Invalid request",
        401: "Authentication needed",
        403: "Access denied",
        404: "Pet not found",
    }
)
def update_profile_pic(files, id):
    """Update profile-pic of a pet
    For this to work, the user has to be the owner of the pet.
    """
    user: Users | None = token_auth.current_user()
    if not user:
        abort(401)
    resource: Pets | None = db.session.scalar(
        sa.select(ResourceModel).where(
            sa.and_(ResourceModel.pet_id == id, ResourceModel.owner_id == user.user_id)
        )
    )
    if not resource:
        abort(404)
    print(files)
    files.get("picture").save(
        os.path.join(current_app.config["UPLOAD_FOLDER"], files.get("picture").filename)
    )
    resource.image = files.get("picture").filename
    db.session.commit()
    return resource


@pets.get("/<int:id>/picture")  # type: ignore
@authenticate(token_auth)
# @response(EmptySchema)
@other_responses(
    {
        400: "Invalid request",
        401: "Authentication needed",
        404: "Pet not found",
    }
)
def get_profile_pic(id):
    """Get profile-pic of a pet"""
    resource = db.get_or_404(ResourceModel, id)
    if resource.image:
        return send_from_directory(
            current_app.config["UPLOAD_FOLDER"], resource.image, as_attachment=True
        )
    abort(404)
