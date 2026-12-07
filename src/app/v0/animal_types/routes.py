import sqlalchemy as sa
from apifairy import authenticate, body, other_responses, response
from flask import Blueprint, abort, request, url_for

from app import db
from app.models import AnimalTypes, Pets

from ..auth.auth import token_auth
from ..decorators import paginated_response
from ..schemas import EmptySchema, HeaderSchema
from .schemas import AnimalTypeSchema

animal_types = Blueprint("animal_types", __name__)
create_schema = AnimalTypeSchema(only=("animal_type",))
update_schema = AnimalTypeSchema(only=("animal_type",), partial=True)
single_schema = AnimalTypeSchema()
collection_schema = AnimalTypeSchema(many=True)

ResourceModel = AnimalTypes

# Todo: Add Examples


@animal_types.get("/<int:id>")  # type: ignore
@authenticate(token_auth)
@response(single_schema, headers=HeaderSchema)
@other_responses({401: "Authentication needed", 404: "Animal type not found"})
def get_by_id(id):
    """Get AnimalType by id"""
    animal_type = db.get_or_404(ResourceModel, id)
    return (
        animal_type,
        200,
        {
            "Link": '<{self}>; rel="self", <{collection}>; rel="collection"'.format(
                self=url_for("animal_types.get_by_id", id=animal_type.animal_type_id),
                collection=url_for("animal_types.get_collection"),
            )
        },
    )


@animal_types.get("/")  # type: ignore
@authenticate(token_auth)
@paginated_response(collection_schema, ResourceModel.animal_type_id)
@other_responses({401: "Authentication needed"})
def get_collection():
    """Get collection of AnimalTypes"""
    return sa.select(ResourceModel)


@animal_types.post("/")  # type: ignore
@authenticate(token_auth, role="admin")
@body(create_schema)
@response(single_schema, 201)
@other_responses(
    {400: "Invalid request body", 401: "Authentication needed", 403: "Access Denied"}
)
def create(animal_type):
    """Creates AnimalType"""
    db.session.add(animal_type)
    db.session.commit()
    return animal_type


# Same route for put and patch, because currently only one property can be changed
@animal_types.put("/<int:id>")  # type: ignore
@authenticate(token_auth, role="admin")
@body(update_schema)
@response(single_schema, 200)
@other_responses(
    {
        400: "Invalid request body",
        401: "Authentication needed",
        403: "Access Denied",
        404: "Animal type not found",
    }
)
def update(args, id):
    """Update AnimalType"""
    resource = db.get_or_404(ResourceModel, id)
    single_schema.load(request.json, instance=resource)
    db.session.commit()
    return resource


@animal_types.delete("/<int:id>")  # type: ignore
@authenticate(token_auth, role="admin")
@response(EmptySchema, 204)
@other_responses(
    {
        401: "Authentication needed",
        403: "Access Denied",
        404: "Animal type not found",
        409: "A Pet still uses this animal type",
    }
)
def delete(id):
    """Delete AnimalType by id"""
    db.get_or_404(ResourceModel, id)
    if db.session.scalar(sa.select(Pets).where(Pets.animal_type_id == id)):
        abort(409)
    db.session.execute(
        sa.delete(ResourceModel).where(ResourceModel.animal_type_id == id)
    )
    db.session.commit()
    return {}
