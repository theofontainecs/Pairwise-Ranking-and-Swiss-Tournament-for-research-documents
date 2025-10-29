import asyncio
import random

from cron.controller.criteria import get_all_criteria
from cron.controller.historique import add_duel_to_history, delete_duel, id_of_existing_duel
from cron.controller.scores import get_extremum_elos, initialize_elo, get_document_elo, get_documents_closest_to_elo
from cron.controller.tasks import get_insertion_task, mark_insertion_task_as_started, mark_insertion_task_as_done
from cron.llm.comparator import Comparator
from cron.llm.connector import OpenAiConnector
from cron.ranking.elo_ranker import compare_documents
from cron.ranking.text_difficulty import compute_text_easiness


async def insert_document(
        comparator: Comparator,
        task_id: int,
        criterion_id: int,
        dichotomy_steps: int = 5,
        max_retries: int = 3
) -> None:
    task = await get_insertion_task(task_id)
    document_id = task.document_id

    min_elo, max_elo = await get_extremum_elos(criterion_id)
    average_elo = (min_elo + max_elo) / 2
    await initialize_elo(document_id, criterion_id, average_elo)

    for step in range(dichotomy_steps):
        current_elo = await get_document_elo(document_id, criterion_id)
        closest_docs = await get_documents_closest_to_elo(criterion_id, current_elo, 15)
        if document_id in closest_docs:
            closest_docs.remove(document_id)
        other_document_id = random.choice(closest_docs)
        k = max_elo - current_elo
        k_other = 10

        print(f'Doc {document_id} vs Doc {other_document_id} (step {step + 1}/{dichotomy_steps})')
        print(
            f'Comparing: doc elo: {current_elo}, other doc elo: {await get_document_elo(other_document_id, criterion_id)}'
        )

        duel_id = await id_of_existing_duel(document_id, other_document_id, criterion_id)
        if duel_id is None:
            duel_id = await add_duel_to_history(document_id, other_document_id, criterion_id)

        retries = 0
        result = 0
        while retries < max_retries:
            try:
                result = await compare_documents(
                    comparator,
                    duel_id,
                    k,
                    k_other
                )
                break
            except ValueError as e:
                print("error")
                retries += 1
                if retries == max_retries:
                    raise e

                if e.args[0] == "Input too large":
                    print("Context window is too large, using another document")
                    closest_docs.remove(other_document_id)
                    await delete_duel(duel_id)
                    other_document_id = random.choice(closest_docs)
                    duel_id = await add_duel_to_history(document_id, other_document_id, criterion_id)
                else:
                    await asyncio.sleep(2)

            except Exception as e:
                retries += 1
                if retries == max_retries:
                    raise e

                print(f"Error during comparison: {e}")
                await asyncio.sleep(2)

        current_elo, other_doc_elo = await asyncio.gather(
            get_document_elo(document_id, criterion_id), get_document_elo(other_document_id, criterion_id)
        )
        print(f'Final elo for document {document_id}: {current_elo}')
        print(f'Final elo for other doc {other_document_id}: {other_doc_elo}')

        # stop if the match is a draw or a loss (since only the best documents are important)
        if result == 0.5 or result == 0:
            break


async def insert_document_from_task(llm: OpenAiConnector, comparator: Comparator, task_id: int, max_retries: int = 3):
    await mark_insertion_task_as_started(task_id)

    task = await get_insertion_task(task_id)
    criteria = await get_all_criteria()

    # remove easiness criterion from standard way to run insertion
    criteria = list(filter(lambda criterion: criterion.alias != "accessible_non_experts", criteria))

    # first we test easiness to ensure the document is not too long
    try:
        await compute_text_easiness(llm, task.document_id, max_retries)
    except ValueError as e:
        if e.args[0] == "Input too large":
            print("Document is too long, removing.")
            return
        else:
            raise e

    for criterion in criteria:
        await insert_document(comparator, task_id, criterion.id, 5, max_retries)

    await mark_insertion_task_as_done(task_id)
    print(f"Finished insertion for document {task.document_id}")
