import database.controller as db
import random


# This function takes a list of floats and an integer N, and rounds the floats rounded so that the sum is equal to N (if possible)
def round_series_retain_integer_sum(xs, n):
    rs = [round(x) for x in xs]
    k = n - sum(rs)
    fs = [x - round(x) for x in xs]
    indices = [i for order, (e, i) in enumerate(reversed(sorted((e, i) for i, e in enumerate(fs)))) if order < k]
    ys = [r + 1 if i in indices else r for i, r in enumerate(rs)]
    return ys


# marks number documents to have their text extracted from the pdf
def select_files(number: int) -> None:
    repartition = db.get_documents_count_by_origin()
    total = db.get_number_of_pdfs()

    stats = list(
        filter(lambda count: count[1] > 0, map(lambda count: (count[0], count[1] / total * number), repartition))
    )

    docs_numbers_float = list(map(lambda count: count[1], stats))
    docs_numbers = round_series_retain_integer_sum(docs_numbers_float, 1000)

    targets = list(filter(lambda c: c[1] > 0, list(zip(map(lambda count: count[0], stats), docs_numbers))))

    for target in targets:
        documents_all_ids = db.get_pdf_from_url(target[0])
        sample_ids = random.sample(documents_all_ids, target[1])
        db.mark_documents_for_ocr(list(map(lambda x: x[0], sample_ids)))
    return None
