from functools import wraps

import sqlalchemy as sa
from apifairy import arguments, response
from flask import request, url_for

from app import db

from .schemas import HeaderSchema, PaginationArgumentsSchema


def paginated_response(
    collection_schema, cursor, argument_schema=PaginationArgumentsSchema
):
    def inner(f):
        @wraps(f)
        def paginate(*args, **kwargs):
            args = list(args)
            pagination = args.pop(-1)
            query = f(*args, **kwargs)
            items = db.session.scalars(
                query.where(cursor >= pagination.get("cursor")).limit(
                    pagination.get("limit") + 1
                )
            ).all()
            links = [
                '<{url}>; rel="self"'.format(
                    url=url_for(
                        request.endpoint or "",
                        cursor=pagination["cursor"],
                        limit=pagination["limit"],
                    )
                )
            ]
            if len(items) > pagination["limit"]:
                links.append(
                    '<{url}>; rel="next"'.format(
                        url=url_for(
                            request.endpoint or "",
                            cursor=items[-1].animal_type_id,
                            limit=pagination["limit"],
                        )
                    )
                )
                items.pop(-1)  # type: ignore
            prev_cursor = db.session.scalar(
                sa.select(cursor).where(
                    cursor >= pagination["cursor"] - pagination["limit"]
                )
            )
            if prev_cursor and prev_cursor != pagination["cursor"]:
                links.append(
                    '<{url}>; rel="prev"'.format(
                        url=url_for(
                            request.endpoint or "",
                            cursor=prev_cursor,
                            limit=pagination["limit"],
                        )
                    )
                )
            return items, {"Link": ",".join(links)}

        return arguments(argument_schema)(
            response(collection_schema, headers=HeaderSchema)(paginate)
        )

    return inner
