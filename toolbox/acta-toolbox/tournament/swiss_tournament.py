# lancer sur les max(nb_docs,1000) premiers docs
# effectuer tous les matchs obtenus avec swiss tournament et les remettre dans l'historique des duels
from datetime import datetime
import time
from tournament.matching import get_matches_swiss_tournament
from tournament.pairwise_comparison import AristoteAPI, Comparator
from utils.aliases import extract_alias_prompt_mapping
from database.documents_controller import get_content
from database.historique_controller import insert_duel_to_hist
from database.scores_controller import get_elo, set_elo, initialize_elos_for_all_documents


def compare_documents(comparator, alias, prompt_system, question, id_doc_a, id_doc_b, ocr_doc_a, ocr_doc_b, k):
    # comparison
    result = comparator.compare(prompt_system, question, ocr_doc_a, ocr_doc_b)
    id_winner = None  # no winner
    if result[0] == 1:
        id_winner = id_doc_a
    elif result[0] == 0:
        id_winner = id_doc_b
    print(f"Résultat des scores : {result[0]} vs {result[1]}")

    # ELO updating
    elo_a = get_elo(id_doc_a, alias)
    elo_b = get_elo(id_doc_b, alias)
    expected_score_a = 1 / (1 + 10 ** ((elo_b - elo_a) / 400))
    expected_score_b = 1 - expected_score_a
    new_elo_a = elo_a + k * (result[0] - expected_score_a)
    new_elo_b = elo_b + k * ((1 - result[0]) - expected_score_b)
    set_elo(id_doc_a, alias, new_elo_a)
    set_elo(id_doc_b, alias, new_elo_b)

    # insertion in hist
    insert_duel_to_hist(id_doc_a, id_doc_b, alias, justification=None, id_winner=id_winner)


def swiss_tournament(alias, nb_round=9, k=32, max_retries=10):
    print("Initialization of document ELOs.\n")
    initialize_elos_for_all_documents()
    criterions = extract_alias_prompt_mapping()
    prompt_system, question = criterions[alias]
    llm_api = AristoteAPI()
    comparator = Comparator(llm_api)
    for i in range(nb_round):
        round_beginning = datetime.now()
        print(f"Round n°{i + 1} : {round_beginning}")
        print("Liste des matchs :")
        matches = get_matches_swiss_tournament(alias)
        print(matches)
        matches_to_retry = []

        for idx, (id_doc_a, id_doc_b) in enumerate(matches):
            print(f"Match n°{idx + 1} entre id_doc_a: {id_doc_a} et id_doc_b: {id_doc_b}")
            ocr_doc_a = get_content(id_doc_a)
            ocr_doc_b = get_content(id_doc_b)

            try:
                compare_documents(
                    comparator, alias, prompt_system, question, id_doc_a, id_doc_b, ocr_doc_a, ocr_doc_b, k
                )

            except Exception as e:
                print(e)
                print(f"Ajout de ({id_doc_a}, {id_doc_b}) dans la liste des matchs à réessayer")

        retry_count = 0
        while matches_to_retry != [] and retry_count < max_retries:
            print(
                f"\nIl reste {len(matches_to_retry)} matchs à réessayer. Essaie n°{retry_count + 1} sur {max_retries}."
            )
            retry_count += 1
            print("Attente de 30 secondes avant de réessayer...")
            time.sleep(30)
            for id_doc_a, id_doc_b in matches_to_retry:
                print(f"Match de secours entre {id_doc_a} et {id_doc_b}")
                ocr_doc_a = get_content(id_doc_a)
                ocr_doc_b = get_content(id_doc_b)

                try:
                    compare_documents(
                        comparator, alias, prompt_system, question, id_doc_a, id_doc_b, ocr_doc_a, ocr_doc_b, k
                    )
                    matches_to_retry.remove((id_doc_a, id_doc_b))

                except Exception as e:
                    print(e)
                    print(f"Erreur lors du match de secours entre ({id_doc_a}, {id_doc_b}).")

        round_end = datetime.now()
        elapsed_time = round_end - round_beginning
        print(f"Fin du round n°{i} : {round_end}. Il a duré : {elapsed_time}\n\n")


if __name__ == "__main__":
    alias = "impact_economique"
    swiss_tournament(alias)
