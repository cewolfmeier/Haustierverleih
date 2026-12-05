from app import ma, db
from app.models import AnimalTypes
from marshmallow import ValidationError, validates

from ..schemas import CamelCaseSchema
import sqlalchemy as sa

class AnimalTypeSchema(ma.SQLAlchemyAutoSchema, CamelCaseSchema):
    class Meta:
        model = AnimalTypes

    @validates("animal_type")
    def validate_animal_type(self, value, **kwargs) -> ValidationError | None:
        if self.instance and value == self.instance.animal_type:
            return
        if len(value) == 0 or db.session.scalar(
            sa.select(AnimalTypes).where(AnimalTypes.animal_type == value)
        ):
            raise ValidationError("Use a different name.")
