import asyncio

from cron.controller.tests import get_test_duel, set_test_document_elo, get_test_document_elo, mark_test_duel_as_failed, \
    mark_test_duel_as_done
from cron.llm.comparator import Comparator


async def compare_test_documents(comparator: Comparator, duel_id: int, k1: float, k2: float) -> float:
    duel = await get_test_duel(duel_id)

    try:
        result = comparator.compare(
            duel.test_criterion.prompt_system, duel.test_criterion.prompt_user, duel.document_1.content,
            duel.document_2.content
        )
    except Exception as e:
        await mark_test_duel_as_failed(duel_id)
        raise e

    winner_id = None  # no winner
    if result[0] == 1:
        winner_id = duel.document_1_id
    elif result[0] == 0:
        winner_id = duel.document_2_id
    print(f"Résultat des scores : {result[0]} vs {result[1]}")

    # ELO updating
    elo_1, elo_2 = await asyncio.gather(
        get_test_document_elo(duel.document_1_id, duel.test_id),
        get_test_document_elo(duel.document_2_id, duel.test_id)
    )

    new_elo_1, new_elo_2 = compute_new_elos(elo_1, elo_2, k1, k2, result[0])

    await asyncio.gather(
        set_test_document_elo(duel.document_1_id, duel.test_id, new_elo_1),
        set_test_document_elo(duel.document_2_id, duel.test_id, new_elo_2)
    )

    await mark_test_duel_as_done(duel_id, winner_id)

    return result[0]


# winner is 1 is 1 is the winner, 0 if 2 is the winner, 0.5 if draw
def compute_new_elos(
        elo1: float, elo2: float, k1: float, k2: float, winner: float
):
    expected_score_1 = 1 / (1 + 10 ** ((elo1 - elo2) / 400))
    expected_score_2 = 1 - expected_score_1
    new_elo_1 = elo1 + k1 * (winner - expected_score_1)
    new_elo_2 = elo2 + k2 * (1 - winner - expected_score_2)

    return new_elo_1, new_elo_2
