import asyncio

from cron.controller.documents import get_document_without_content, mark_document_unavailable, add_content_to_document
from .process_document import queue_length, add_to_queue, check_queue_status, get_queue_ids


async def run_ocr_on_documents(
        concurrent_number: int = 1,
        tournament_documents: bool = False
):
    print("Starting OCR on all documents...")
    total = 0
    skipped = 0
    documents = await get_document_without_content(concurrent_number, tournament_documents)
    while len(documents) > 0 or queue_length() > 0:
        # add documents to queue if there is some
        for document in documents:
            if not (add_to_queue(document.id, document.url, document.title)):
                await mark_document_unavailable(document.id)
                skipped += 1
        # check if some documents are done
        results = check_queue_status()
        for result in results:
            total += 1
            await add_content_to_document(result[0], result[1])
        await asyncio.sleep(5)
        documents = await get_document_without_content(concurrent_number - queue_length(), removed_ids=get_queue_ids())
        print(f"\rAdded OCR to {total} documents so far, skipped {skipped}", end="")
