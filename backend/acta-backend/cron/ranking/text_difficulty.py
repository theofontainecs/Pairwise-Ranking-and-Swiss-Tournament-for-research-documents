import asyncio
import re

from cron.controller.criteria import get_criterion_id_from_alias, get_criterion
from cron.controller.documents import mark_document_as_too_long, get_document_content
from cron.controller.scores import set_document_elo, get_documents_with_no_elo
from cron.llm.connector import LlmConnector, OpenAiConnector


def get_word_count(input_text: str) -> int:
    words = re.findall(r'\b\w+\b', input_text.lower())

    words = [word for word in words if not word.isdigit()]
    return len(words)


async def compute_text_easiness(llm: LlmConnector, document_id: int, max_retries: int = 3) -> float:
    criterion_id = await get_criterion_id_from_alias("accessible_non_experts")
    criterion = await get_criterion(criterion_id)
    document_content = await get_document_content(document_id)

    fails = 0
    while fails < max_retries:
        try:
            llm_response = llm.call_api(
                messages=[
                    {
                        "role": "user",
                        "content": criterion.prompt_user + document_content
                    }
                ]
            )

            llm_response = llm_response.split('[')[1].split(']')[0]
            llm_response = llm_response.splitlines()
            llm_response = [line.split(',')[0] for line in llm_response]
            llm_response = list(filter(lambda x: len(x) > 0, llm_response))
            num_difficult_words = len(llm_response)
            word_count = get_word_count(document_content)

            break
        except ValueError as e:
            fails += 1
            if fails == max_retries:
                raise e

            if e.args[0] == "Input too large":
                print("Document is too large for the LLM, removing from the app")
                await mark_document_as_too_long(document_id)
                raise e

            print(f"Error calling LLM : {e}")
        except Exception as e:
            fails += 1
            if fails == max_retries:
                raise e
            print(f"Error calling LLM API: {e}")

    # Easiness is inversely proportional to the number of difficult words

    score = 1000 - num_difficult_words / word_count * 1e3 if word_count > 0 else 0.0
    await set_document_elo(document_id, criterion_id, score)

    return score


async def compute_explainability_for_tournament(llm: LlmConnector):
    """
    Compute the explainability scores for all documents in a tournament.
    This function assumes that the tournament has been run and documents have ELO scores.
    """
    criterion_id = await get_criterion_id_from_alias("accessible_non_experts")
    docs_with_no_elo = await get_documents_with_no_elo(criterion_id, 1000, True)
    index = 0
    removed = 0
    for document_id in docs_with_no_elo:
        print(f'Step {index}/1000 : Processing document {document_id}...')
        try:
            score = await compute_text_easiness(llm, document_id)
        except ValueError:
            removed += 1
            continue
        except RuntimeError:
            print("Too much errors for document")
            continue
        print(f"Computed score for document {document_id}: {score:.2f}")
        index += 1

    print(f"removed {removed} documents because they were too long")


if __name__ == "__main__":
    async def main():
        llm = OpenAiConnector()
        await compute_explainability_for_tournament(llm)


    asyncio.run(main())
