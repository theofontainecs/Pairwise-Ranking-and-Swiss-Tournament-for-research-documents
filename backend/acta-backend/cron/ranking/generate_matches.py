from typing import Optional

from cron.controller.scores import get_documents_id_ordered_by_elo_desc
from cron.controller.historique import id_of_existing_duel, add_duel_to_history
import random
from itertools import combinations


# generate matches for swiss tournament
async def generate_matches_swiss_tournament(criterion_id, number_of_groups=4, task_id: Optional[int] = None) -> None:
    ordered_id_documents = await get_documents_id_ordered_by_elo_desc(criterion_id, 1000, True)
    number_of_documents = len(ordered_id_documents)

    # nb of docs per groups divided by number_of_groups and as many as possible even groups
    nb_docs_per_group_base = ((number_of_documents // number_of_groups) // 2) * 2
    remaining = number_of_documents - nb_docs_per_group_base * number_of_groups
    nb_docs_per_group = [nb_docs_per_group_base for _ in range(number_of_groups)]

    i = 0
    while remaining >= 2:
        nb_docs_per_group[i] += 2
        remaining -= 2
        i += 1
    if remaining == 1:
        nb_docs_per_group[-1] += 1

    # split docs in subgroups
    index = 0
    groups = []
    for group_size in nb_docs_per_group:
        group = ordered_id_documents[index:index + group_size]
        groups.append(group)
        index += group_size

    # create random pairs within each group not already appeared in a match
    for group in groups:
        group = group.copy()
        random.shuffle(group)

        possible_pairs = combinations(group, 2)

        used_ids = set()

        for id_doc_a, id_doc_b in possible_pairs:
            if id_doc_a in used_ids or id_doc_b in used_ids:
                continue

            if not await id_of_existing_duel(id_doc_a, id_doc_b, criterion_id):
                await add_duel_to_history(id_doc_a, id_doc_b, criterion_id, None, task_id)
                used_ids.update([id_doc_a, id_doc_b])
