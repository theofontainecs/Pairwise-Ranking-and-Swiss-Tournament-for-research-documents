import asyncio

from cron.elastic.importation import import_elastic_to_local_database
from cron.ocr.ocr import run_ocr_on_documents


async def importation_ocr_cron():
    print("Importing data from rd-agri elasticsearch server...")
    await import_elastic_to_local_database(100)

    print("Import done, checking OCR...")
    await run_ocr_on_documents(1)

    print("Done!")


if __name__ == "__main__":
    asyncio.run(importation_ocr_cron())
