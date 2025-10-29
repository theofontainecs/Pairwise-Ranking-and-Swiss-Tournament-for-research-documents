import asyncio

from cron.controller.publications import import_publication
from cron.elastic.connector import get_publications


async def import_elastic_to_local_database(batch_size: int):
    publications = get_publications(batch_size)
    count = 0
    while len(publications) > 0:
        publications = get_publications(batch_size, publications[-1]["sort"])
        for publication in publications:
            await import_publication(publication["_source"])
        count += 1
        print(count, publications[-1]["sort"], flush=True)


if __name__ == "__main__":
    asyncio.run(import_elastic_to_local_database(50))
