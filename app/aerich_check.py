"""
Bootstrap the aerich tracking table on a fresh DB.
Used by entrypoint.sh when the aerich table does not exist.

We cannot call `aerich init-db` (CLI or Python API) inside a container because
migrations/ is already baked into the image — aerich sees the directory and
raises FileExistsError before doing anything.

Instead: create only the aerich table via generate_schemas, then let
`aerich upgrade` apply every migration from the beginning (it handles an
empty aerich table correctly).
"""
import asyncio

from tortoise import Tortoise

from app.config import TORTOISE_ORM


async def main() -> None:
    # Use a config that only includes aerich.models so generate_schemas
    # creates just the aerich tracking table, nothing else.
    config = {
        "connections": TORTOISE_ORM["connections"],
        "apps": {
            "aerich": {
                "models": ["aerich.models"],
                "default_connection": "default",
            }
        },
    }
    await Tortoise.init(config=config)
    await Tortoise.generate_schemas(safe=True)
    await Tortoise.close_connections()


asyncio.run(main())
