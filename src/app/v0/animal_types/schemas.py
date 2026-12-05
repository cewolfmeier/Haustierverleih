import sqlalchemy as sa
from marshmallow import ValidationError, validates

from app import db, ma
from app.models import AnimalTypes

from ..schemas import CamelCaseSchema


class AnimalTypeSchema(ma.SQLAlchemyAutoSchema, CamelCaseSchema):
    class Meta:
        model = AnimalTypes
        load_instance = True

    @validates("animal_type")
    def validate_animal_type(self, value, **kwargs) -> ValidationError | None:
        if (self.instance is None and self.partial) or (
            self.instance and value == self.instance.animal_type
        ):
            return
        if len(value) == 0 or db.session.scalar(
            sa.select(AnimalTypes).where(AnimalTypes.animal_type == value)
        ):
            raise ValidationError("Use a different name.")
