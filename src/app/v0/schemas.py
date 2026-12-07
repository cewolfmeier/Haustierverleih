import uuid

from apifairy.fields import FileField
from flask import current_app
from marshmallow import ValidationError, post_load
from marshmallow.fields import Int, String
from marshmallow.validate import Range
from werkzeug.utils import secure_filename

from app import ma


# Helper from https://marshmallow.readthedocs.io/en/3.x-line/examples/inflection.html
def camelcase(s):
    parts = iter(s.split("_"))
    return next(parts) + "".join(i.title() for i in parts)


class CamelCaseSchema(ma.Schema):
    """Schema that uses camel-case for its external representation
    and snake-case for its internal representation.
    """

    def on_bind_field(self, field_name, field_obj):
        field_obj.data_key = camelcase(field_obj.data_key or field_name)


class EmptySchema(ma.Schema):
    pass


class HeaderSchema(ma.Schema):
    # RFC 8299: Web Linking
    link = String(data_key="Link")


class PaginationArgumentsSchema(ma.Schema):
    cursor = Int(load_default=0)
    limit = Int(load_default=20, validate=Range(min=0))


# This function was taken from the official Flask documentation
def allowed_file(file):
    if not (
        "." in file.filename
        and file.filename.rsplit(".", 1)[1].lower()
        in current_app.config["ALLOWED_EXTENSIONS"]
    ):
        raise ValidationError(
            f"file error. accepted files are {current_app.config["ALLOWED_EXTENSIONS"]}"
        )


class FileSchema(CamelCaseSchema):
    picture = FileField(validate=allowed_file)

    @post_load
    def convert_filename(self, item, many, **kwargs):
        item["picture"].filename = secure_filename(item["picture"].filename)
        item["picture"].filename = (
            str(uuid.uuid4()) + "." + item["picture"].filename.rsplit(".", 1)[1].lower()
        )
        return item
