import asyncio
import argparse

from cron.controller.scores import update_scores
from cron.elastic.importation import import_elastic_to_local_database
from cron.llm.comparator import Comparator
from cron.llm.connector import OpenAiConnector
from cron.ocr.ocr import run_ocr_on_documents
from cron.ranking.insertion import insert_document_from_task
from cron.ranking.swiss_tournament import run_swiss_tournament

parser = argparse.ArgumentParser("rd-agri exporter toolbox")
subparsers = parser.add_subparsers(dest="command", help="Commands")

# Import command
import_parser = subparsers.add_parser("import", help="Import documents from RD-Agri elasticsearch")
import_parser.add_argument("batch-size", help="Number of documents imported concurrently", default=50)

# Select files command
select_parser = subparsers.add_parser("select-files", help="Select files for OCR treatment")
select_parser.add_argument("count", type=int, help="Number of files to select")

# Run tournament command
tournament_parser = subparsers.add_parser("run-tournament", help="Run swiss tournament on given criterion")
tournament_parser.add_argument("task-id", type=int, help="ID of the task for swiss tournament")
tournament_parser.add_argument("--max-retries", type=int, help="Max number of duel retries", default=3)

# Run OCR on all files command
ocr_all_parser = subparsers.add_parser("run-ocr", help="Run OCR on all files")
ocr_all_parser.add_argument("concurrent-documents", type=int, help="Number of files to process", default=1)
ocr_all_parser.add_argument("--tournament", type=bool, help="Run on tournament documents only", action="store_true")

update_parser = subparsers.add_parser("update-scores", help="Update scores in the database")
update_criterion = update_parser.add_argument("criterion-id", type=int, help="Criterion to update scores for")

explainability_parser = subparsers.add_parser(
    "compute-explainability", help="Computes an explainability score for each document"
)
explainability_parser.add_argument("--count", type=int, help="Number of documents to process")
explainability_parser.add_argument("--tournament", help="Process tournament documents", action="store_true")

# Run dichotomic insertion command
insertion_parser = subparsers.add_parser("run-insertion", help="Run dichotomic insertion on the given criterion")
insertion_parser.add_argument("task-id", type=int, help="ID the insertion task")
insertion_parser.add_argument("--max-retries", type=int, help="Maximum number of retries for LLM calls", default=3)

if __name__ == "__main__":
    args = parser.parse_args()

    if args.command == "import":
        asyncio.run(import_elastic_to_local_database(args.batch_size))

    if args.command == "run-ocr":
        asyncio.run(run_ocr_on_documents(args.concurrent_documents, args.tournament))

    if args.command == "run-tournament":
        llm_connector = OpenAiConnector()
        comparator = Comparator(llm_connector)
        asyncio.run(run_swiss_tournament(comparator, args.task_id, max_retries=args.max_retries))

    if args.command == "update-scores":
        asyncio.run(update_scores(args.criterion_id))
        print(f"Scores updated for criterion: {args.criterion_id}")

    if args.command == "run-insertion":
        llm = OpenAiConnector()
        comparator = Comparator(llm)
        asyncio.run(insert_document_from_task(llm, comparator, args.task_id, args.max_retries))

    if args.command == "easiness-tournament":
        llm = OpenAiConnector()
