import sqlalchemy as sa
from marshmallow import ValidationError, validates
from marshmallow.fields import String
from marshmallow.validate import Length
from marshmallow_sqlalchemy import auto_field
from marshmallow_sqlalchemy.fields import Nested

from app import db, ma
from app.models import Roles, Users

from ..pets.schemas import PetSchema
from ..roles.schemas import RoleSchema
from ..schemas import CamelCaseSchema


class UserSchema(ma.SQLAlchemyAutoSchema, CamelCaseSchema):
    class Meta:
        model = Users
        load_instance = True
        include_fk = True

    username = auto_field(required=True, validate=Length(min=1))
    password = String(load_only=True, required=True)
    password_old = String(load_only=True, required=True)
    role = Nested(RoleSchema())
    owned_pets = Nested(
        PetSchema(exclude=("owner_id", "owned", "borrower_id", "borrowed")), many=True
    )
    borrowed_pets = Nested(
        PetSchema(exclude=("owner_id", "owned", "borrower_id", "borrowed")), many=True
    )

    @validates("username")
    def validate_username(self, value, **kwargs) -> ValidationError | None:
        known_user = db.session.scalar(sa.select(Users).where(Users.username == value))
        if self.instance and known_user and self.instance != known_user:
            raise ValidationError("Use a different username.")

    @validates("role_id")
    def validate_role_id(self, value, **kwargs) -> ValidationError | None:
        if not db.session.scalar(sa.select(Roles).where(Roles.role_id == value)):
            raise ValidationError("Unkown role.")

    @validates("password_old")
    def validate_password_change(
        self, password_old, **kwargs
    ) -> ValidationError | None:
        if self.instance and not self.instance.check_password(password_old):
            raise ValidationError("Password change error")
