from database.scores_controller import get_ordered_id_documents
from database.historique_controller import check_duel_in_hist
import random
from itertools import combinations


def get_matches_swiss_tournament(alias, nb_groups=4):
    ordered_id_documents = get_ordered_id_documents(alias, swiss_tournament=True)
    nb_docs = len(ordered_id_documents)

    # nb of docs per groups divided by 4 and as many as possible even groups
    nb_docs_per_group_base = ((
                                          nb_docs // nb_groups) // 2) * 2  # largest even number less than or equal to total_docs / num_groups
    remaining = nb_docs - nb_docs_per_group_base * nb_groups
    nb_docs_per_group = [nb_docs_per_group_base for _ in range(nb_groups)]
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
    matches = []
    for group in groups:
        group = group.copy()
        random.shuffle(group)

        possible_pairs = combinations(group, 2)

        used_ids = set()

        for id_doc_a, id_doc_b in possible_pairs:
            if id_doc_a in used_ids or id_doc_b in used_ids:
                continue

            if not check_duel_in_hist(id_doc_a, id_doc_b, alias):
                matches.append((id_doc_a, id_doc_b))
                used_ids.update([id_doc_a, id_doc_b])

    return matches


if __name__ == "__main__":
    print(get_matches_swiss_tournament("impact_economique"))
