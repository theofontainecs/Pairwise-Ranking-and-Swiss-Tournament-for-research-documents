import asyncio

from cron.controller.documents import get_documents_count_by_origin, get_number_of_pdfs, get_pdfs_from_website, \
    mark_document_as_tournament
import random


# This function takes a list of floats and an integer N, and rounds the floats rounded so that the sum is equal to N (if possible)
def round_series_retain_integer_sum(xs, n):
    rs = [round(x) for x in xs]
    k = n - sum(rs)
    fs = [x - round(x) for x in xs]
    indices = [i for order, (e, i) in enumerate(reversed(sorted((e, i) for i, e in enumerate(fs)))) if order < k]
    ys = [r + 1 if i in indices else r for i, r in enumerate(rs)]
    return ys


# marks number documents to have their text extracted from the pdf, using the same repartition as the documents in the database
async def select_files(number: int) -> None:
    repartition, total = await asyncio.gather(get_documents_count_by_origin(), get_number_of_pdfs())

    stats = list(
        filter(lambda count: count[1] > 0, map(lambda count: (count[0], count[1] / total * number), repartition))
    )

    docs_numbers_float = list(map(lambda count: count[1], stats))

    # keep 1000 documents for tournament but using the distribution closest to the real one
    docs_numbers = round_series_retain_integer_sum(docs_numbers_float, number)

    targets = list(filter(lambda c: c[1] > 0, list(zip(map(lambda count: count[0], stats), docs_numbers))))

    async def chose_documents(target):
        documents_all_ids = await get_pdfs_from_website(target[0])
        print(documents_all_ids)
        sample_ids = random.sample(documents_all_ids, target[1])
        await mark_document_as_tournament(list(map(lambda x: x, sample_ids)), True)

    await asyncio.gather(*(chose_documents(target) for target in targets))

    return None
