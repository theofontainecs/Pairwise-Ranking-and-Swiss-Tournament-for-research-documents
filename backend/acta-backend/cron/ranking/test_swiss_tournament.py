import asyncio

from cron.controller.tasks import get_test_task, get_test_documents, mark_test_task_as_done
from cron.controller.tests import initialize_test_elo, get_number_of_test_duels_associated_to_task, \
    get_test_duels_associated_to_task_to_do, delete_test_duel, get_failed_test_duels_for_task, update_test_scores
from cron.llm.comparator import Comparator
from cron.ranking.elo_test_ranker import compare_test_documents
from cron.ranking.generate_test_matches import generate_matches_test
from cron.utils.timer import verify_can_run


async def run_test_swiss_tournament(comparator: Comparator, task_id: int, k=32, max_retries=3,
                                    check_time: bool = False):
    task = await get_test_task(task_id)
    tournament_documents_ids = await get_test_documents(task.test_id)

    print("Initialization of document ELOs.\n")
    await asyncio.gather(
        *(initialize_test_elo(document_id, task.test_id) for document_id in tournament_documents_ids)
    )

    if await get_number_of_test_duels_associated_to_task(task_id) == 0:
        print("Generating match list for this round...")
        await generate_matches_test(task.test_id, 4, task_id=task_id)
    else:
        print("Match list already generated, skipping...")

    print(f"Starting matches for task {task_id}")
    match_list = await get_test_duels_associated_to_task_to_do(task_id)
    remaining_matches = len(match_list)

    while remaining_matches > 0:
        print(f"{remaining_matches} remaining in this task...\r")
        try:
            if check_time:
                verify_can_run()
            await compare_test_documents(comparator, match_list[0], k, k)
        except RuntimeError as e:
            print(f"Duel {match_list[0]} failed, waiting to retry\nDetails : {e}")
        except ValueError as e:
            if e.args[0] == "Input too large":
                print(f"Duel {match_list[0]} has a too large context, removing.")
                await delete_test_duel(match_list[0])  # we delete the duel since it will never run
            else:
                print(f"Duel {match_list[0]} failed, waiting to retry\nDetails : {e}")

        match_list = await get_test_duels_associated_to_task_to_do(task_id)
        remaining_matches = len(match_list)

    print("First matches finished for this task, starting failed matches again...")

    for _ in range(max_retries):
        failed_duel_list = await get_failed_test_duels_for_task(task_id)
        number_of_failed_duels = len(failed_duel_list)
        if number_of_failed_duels == 0:
            break
        print(f"{number_of_failed_duels} matches to retry, starting...")
        for index, failed_duel in enumerate(failed_duel_list):
            print(f"Match {index}/{number_of_failed_duels}\r")
            try:
                if check_time:
                    verify_can_run()
                await compare_test_documents(comparator, failed_duel, k, k)
            except RuntimeError as e:
                print(f"Duel {failed_duel} failed again, waiting to retry\nDetails : {e}")
            except ValueError as e:
                if e.args[0] == "Input too large":
                    print(f"Duel {failed_duel} has a too large context, removing.")
                    await delete_test_duel(failed_duel)  # we delete the duel since it will never run
                else:
                    print(f"Duel {failed_duel} failed, waiting to retry\nDetails : {e}")

    print(f"Updating scores for test criterion {task.test_criterion.name}")
    await update_test_scores(task.test_id)

    await mark_test_task_as_done(task_id)
    print(f"Task {task_id} finished.")
