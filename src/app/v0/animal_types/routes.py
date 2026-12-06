import sqlalchemy as sa
from apifairy import authenticate, body, other_responses, response, arguments
from flask import Blueprint, abort, request, url_for

from app import db
from app.models import AnimalTypes, Pets

from ..auth.auth import token_auth
from ..schemas import EmptySchema, HeaderSchema, PaginationArgumentsSchema
from .schemas import AnimalTypeSchema

animal_types = Blueprint("animal_types", __name__)
create_schema = AnimalTypeSchema(only=("animal_type",))
update_schema = AnimalTypeSchema(only=("animal_type",), partial=True)
single_schema = AnimalTypeSchema()
collection_schema = AnimalTypeSchema(many=True)

ResourceModel = AnimalTypes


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
@arguments(PaginationArgumentsSchema)
@response(collection_schema, headers=HeaderSchema)
@other_responses({401: "Authentication needed"})
def get_collection(pagination):
    """Get collection of AnimalTypes"""
    animal_types = db.session.scalars(
        sa.select(ResourceModel)
        .where(ResourceModel.animal_type_id >= pagination["cursor"])
        .limit(pagination["limit"] + 1)
    ).all()
    links = [
        '<{url}>; rel="self"'.format(
            url=url_for(
                "animal_types.get_collection",
                cursor=pagination["cursor"],
                limit=pagination["limit"],
            )
        )
    ]
    if len(animal_types) > pagination["limit"]:
        links.append(
            '<{url}>; rel="next"'.format(
                url=url_for(
                    "animal_types.get_collection",
                    cursor=animal_types[-1].animal_type_id,
                    limit=pagination["limit"],
                )
            )
        )
        animal_types.pop(-1) # type: ignore
    last_cursor = db.session.scalar(
        sa.select(AnimalTypes.animal_type_id).where(
            AnimalTypes.animal_type_id >= pagination["cursor"] - pagination["limit"]
        )
    )
    if last_cursor and last_cursor != animal_types[0].animal_type_id:
        links.append(
            '<{url}>; rel="prev"'.format(
                url=url_for(
                    "animal_types.get_collection",
                    cursor=last_cursor,
                    limit=pagination["limit"],
                )
            )
        )
    return animal_types, 200, {"Link": ",".join(links)}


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
