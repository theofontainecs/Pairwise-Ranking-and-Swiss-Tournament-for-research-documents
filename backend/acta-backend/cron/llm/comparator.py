from cron.llm.connector import LlmConnector
import time


class Comparator:
    def __init__(self, llm_api: LlmConnector):
        self.llm_api = llm_api

    def compare(self, system_prompt: str, question: str, passage_a: str, passage_b: str, max_retries: int = 3) -> tuple:
        messages_1 = self.llm_api.build_prompt(system_prompt, question, passage_a, passage_b)
        messages_2 = self.llm_api.build_prompt(system_prompt, question, passage_b, passage_a)

        responses = []
        for messages in messages_1, messages_2:
            fails = 0
            is_response_valid = False
            response = ""
            while fails < max_retries and not is_response_valid:
                try:
                    response = self.llm_api.call_api(messages)
                    print(response)
                    if not (
                            response.startswith("Passage A") or
                            response.startswith("Passage B")):
                        print(f"Error from API: {response}")
                        raise RuntimeError(response)
                    else:
                        is_response_valid = True
                except RuntimeError as e:
                    fails += 1
                    time.sleep(2)

                    # in case it always fail, we raise an error
                    if fails == max_retries:
                        raise RuntimeError(f"Max number of retries exceeded, aborting : {e}")

            if response.startswith("Passage A"):
                responses.append("Passage A")
            elif response.startswith("Passage B"):
                responses.append("Passage B")

        res1, res2 = responses

        if res1 == "Passage A" and res2 == "Passage B":
            return 1.0, 0.0
        elif res1 == "Passage B" and res2 == "Passage A":
            return 0.0, 1.0
        elif res1 == res2:
            return 0.5, 0.5
        else:
            # Impossible case, should not happen
            raise ValueError(f"Incohérence dans les réponses : '{res1}' vs '{res2}' (ce cas est impossible)")
