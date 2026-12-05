from app import ma
from app.models import Roles

from ..schemas import CamelCaseSchema


class RoleSchema(ma.SQLAlchemyAutoSchema, CamelCaseSchema):
    class Meta:
        model = Roles
        load_instance = True
