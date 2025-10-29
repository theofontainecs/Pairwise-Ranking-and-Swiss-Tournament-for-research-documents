from time import sleep

import elastic.connector as es
import database.controller as db
from utils.select_files import select_files
import argparse
import docling.process_document as ocr
from tournament.swiss_tournament import swiss_tournament

parser = argparse.ArgumentParser("rd-agri exporter toolbox")
subparsers = parser.add_subparsers(dest="command", help="Commands")

# Import command
import_parser = subparsers.add_parser("import", help="Import documents from RD-Agri elasticsearch")

# Select files command
select_parser = subparsers.add_parser("select-files", help="Select files for OCR treatment")
select_parser.add_argument("count", type=int, help="Number of files to select")

# Run OCR on selected files command
ocr_parser = subparsers.add_parser("run-ocr", help="Run OCR on selected files")
ocr_parser.add_argument("count", type=int, help="Number of files to process")

# Run tournament command
tournament_parser = subparsers.add_parser("run-tournament", help="Run swiss tournament on given criterion")
tournament_parser.add_argument("criterion", type=str, help="Tournament criterion")
tournament_parser.add_argument("--rounds", type=int, help="Number of rounds to run", default=9)

# Run OCR on all files command
ocr_all_parser = subparsers.add_parser("run-ocr-all", help="Run OCR on all files")
ocr_all_parser.add_argument("count", type=int, help="Number of files to process")


def add_publication(publication: dict) -> None:
    """
    Add publications to the database
    """
    publication_id = db.insert_publication(publication)
    if publication["documents"] and publication_id:
        db.insert_documents(publication["documents"], publication_id)


def import_elastic_to_local_database(batch_size: int):
    publications = es.get_publications(batch_size)
    count = 0
    while len(publications) > 0:
        publications = es.get_publications(batch_size, publications[-1]["sort"])
        for publication in publications:
            add_publication(publication["_source"])
        count += 1
        print(count, publications[-1]["sort"], flush=True)


if __name__ == "__main__":
    args = parser.parse_args()

    if args.command == "import":
        import_elastic_to_local_database(200)

    if args.command == "select-files":
        select_files(args.count)
        print("Done!")

    if args.command == "run-ocr":
        print("Starting OCR on selected documents...")
        i = 0
        documents = db.get_document_for_tournament(args.count)
        while len(documents) > 0 or ocr.queue_length() > 0:
            # add documents to queue if there is some
            for document in documents:
                if not (ocr.add_to_queue(document[0], document[1], document[2])):
                    db.replace_document_from_ocr(document.id)
            # check if some documents are done
            results = ocr.check_queue_status()
            for result in results:
                i += 1
                db.add_ocr_to_document(result[0], result[1])
            sleep(5)
            documents = db.get_document_for_tournament(args.count - ocr.queue_length())
            print(f"\rAdded OCR to {i} documents so far", end="")

    if args.command == "run-ocr-all":
        print("Starting OCR on all documents...")
        total = 0
        skipped = 0
        documents = db.get_document_without_ocr(args.count)
        while len(documents) > 0 or ocr.queue_length() > 0:
            # add documents to queue if there is some
            for document in documents:
                if not (ocr.add_to_queue(document[0], document[1], document[2])):
                    db.mark_document_unavailable(document.id)
                    skipped += 1
            # check if some documents are done
            results = ocr.check_queue_status()
            for result in results:
                total += 1
                db.add_ocr_to_document(result[0], result[1])
            sleep(5)
            documents = db.get_document_without_ocr(args.count - ocr.queue_length(), ocr.get_queue_ids())
            print(f"\rAdded OCR to {total} documents so far, skipped {skipped}", end="")

    if args.command == "run-tournament":
        print(f"Lancement du tournoi sur le critère : '{args.criterion}' avec {args.rounds} rounds.")
        swiss_tournament(args.criterion, args.rounds)
