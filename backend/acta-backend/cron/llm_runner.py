import asyncio

from cron.controller.tasks import get_pending_test_tasks, get_pending_tournament_tasks, get_pending_insertion_tasks
from cron.llm.comparator import Comparator
from cron.llm.connector import OpenAiConnector
from cron.ranking.insertion import insert_document_from_task
from cron.ranking.swiss_tournament import run_swiss_tournament
from cron.ranking.test_swiss_tournament import run_test_swiss_tournament
from cron.utils.timer import verify_can_run


async def llm_tasks_cron():
    llm = OpenAiConnector()
    comparator = Comparator(llm)

    print("Starting test tasks...")
    test_tasks = await get_pending_test_tasks()
    for test_task in test_tasks:
        await run_test_swiss_tournament(comparator, test_task, max_retries=3, check_time=True)

    print("Test tasks done, starting tournaments...")
    tournament_tasks = await get_pending_tournament_tasks()
    for tournament_task in tournament_tasks:
        await run_swiss_tournament(comparator, tournament_task, max_retries=3, check_time=True)

    print("Tournaments done, starting insertions...")
    insertion_tasks = await get_pending_insertion_tasks()
    for insertion_task in insertion_tasks:
        verify_can_run()
        await insert_document_from_task(llm, comparator, insertion_task, max_retries=3)


if __name__ == "__main__":
    asyncio.run(llm_tasks_cron())
