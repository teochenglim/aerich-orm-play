"""
Standalone migration runner — called by the K8s init container.

Mirrors the correct aerich workflow:
  Fresh DB   → aerich init-db  (creates schema + aerich tracking table)
  Always     → aerich upgrade  (apply pending migrations or no-op)
"""
import asyncio
import logging
import subprocess
import sys

from tortoise import Tortoise

from app.config import TORTOISE_ORM

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


async def wait_for_db(retries: int = 15, delay: int = 2) -> None:
    for attempt in range(1, retries + 1):
        try:
            await Tortoise.init(config=TORTOISE_ORM)
            await Tortoise.close_connections()
            return
        except Exception as e:
            logger.info(f"DB not ready (attempt {attempt}/{retries}): {e}")
            if attempt == retries:
                logger.error("DB never became ready, aborting")
                sys.exit(1)
            await asyncio.sleep(delay)


async def is_initialized() -> bool:
    """Check if aerich tracking table exists — indicates DB was already initialised."""
    await Tortoise.init(config=TORTOISE_ORM)
    conn = Tortoise.get_connection("default")
    try:
        await conn.execute_query("SELECT 1 FROM aerich LIMIT 1")
        return True
    except Exception:
        return False
    finally:
        await Tortoise.close_connections()


def run(cmd: list[str]) -> None:
    logger.info(f"Running: {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


async def main() -> None:
    await wait_for_db()

    if not await is_initialized():
        logger.info("Fresh DB detected — running aerich init-db...")
        run(["uv", "run", "aerich", "init-db"])
    else:
        logger.info("DB already initialised — skipping init-db")

    logger.info("Running aerich upgrade...")
    run(["uv", "run", "aerich", "upgrade"])
    logger.info("Migrations complete")


if __name__ == "__main__":
    asyncio.run(main())
