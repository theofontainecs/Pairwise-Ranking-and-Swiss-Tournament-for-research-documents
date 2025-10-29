import asyncio

from cron.controller.historique import get_duel, mark_duel_as_done, mark_duel_as_failed
from cron.controller.scores import get_document_elo, set_document_elo
from cron.llm.comparator import Comparator


async def compare_documents(comparator: Comparator, duel_id: int, k1: float, k2: float) -> float:
    duel = await get_duel(duel_id)

    try:
        result = comparator.compare(
            duel.criterion.prompt_system, duel.criterion.prompt_user, duel.document_1.content, duel.document_2.content
        )
    except Exception as e:
        await mark_duel_as_failed(duel_id)
        raise e

    winner_id = None  # no winner
    if result[0] == 1:
        winner_id = duel.document_1_id
    elif result[0] == 0:
        winner_id = duel.document_2_id
    print(f"Résultat des scores : {result[0]} vs {result[1]}")

    # ELO updating
    elo_1, elo_2 = await asyncio.gather(
        get_document_elo(duel.document_1_id, duel.criterion_id), get_document_elo(duel.document_2_id, duel.criterion_id)
    )

    new_elo_1, new_elo_2 = compute_new_elos(elo_1, elo_2, k1, k2, result[0])

    await asyncio.gather(
        set_document_elo(duel.document_1_id, duel.criterion_id, new_elo_1),
        set_document_elo(duel.document_2_id, duel.criterion_id, new_elo_2)
    )

    await mark_duel_as_done(duel_id, winner_id)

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
