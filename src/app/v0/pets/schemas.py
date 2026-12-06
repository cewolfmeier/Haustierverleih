from marshmallow_sqlalchemy import auto_field
from marshmallow_sqlalchemy.fields import Nested

from app import ma
from app.models import Pets

from ..animal_types.schemas import AnimalTypeSchema
from ..schemas import CamelCaseSchema


class PetSchema(ma.SQLAlchemyAutoSchema, CamelCaseSchema):
    class Meta:
        model = Pets
        load_instance = True
        include_fk = True

    image = auto_field(required=False)
    owner_id = auto_field(dump_only=True)
    borrower_id = auto_field(load_only=True)
    animal_type_id = auto_field(load_only=True)
    borrowed = Nested("UserSchema", only=("user_id", "username"))
    owned = Nested("UserSchema", only=("user_id", "username"))
    animal_type = Nested(AnimalTypeSchema)
