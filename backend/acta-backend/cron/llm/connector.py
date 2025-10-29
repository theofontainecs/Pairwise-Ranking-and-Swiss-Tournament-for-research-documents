from abc import ABC, abstractmethod

import openai
from openai import OpenAI

from settings import get_settings


class LlmConnector(ABC):
    def __init__(self, api_key: str, model: str, temperature: float = 0.15):
        self.api_key = api_key
        self.model = model
        self.temperature = temperature

    @abstractmethod
    def call_api(self, messages: list) -> str:
        """Effectue un appel API et retourne la réponse du modèle"""
        pass

    @abstractmethod
    def build_prompt(self, system_prompt: str, question: str, passage_a: str, passage_b: str) -> list:
        """Construit le prompt selon le modèle de l'API"""
        pass


class OpenAiConnector(LlmConnector):
    def __init__(self, model: str = get_settings().aristote_model_name, temperature: float = 0.15,
                 base: str = get_settings().aristote_api_url):
        api_key = get_settings().aristote_api_key
        self.client = OpenAI(api_key=api_key, base_url=base)
        super().__init__(api_key, model, temperature)

    def build_prompt(self, system_prompt: str, question: str, passage_a: str, passage_b: str) -> list:
        user_text = (
            f"Étant donné la question suivante : {question}, compare les deux passages suivants.\n\n"
            f"<PassageA>{passage_a}</PassageA>\n\n"
            f"<PassageB>{passage_b}</PassageB>\n\n"
            "Bien sûr, le passage le plus pertinent est :"
        )
        return [
            {"role": "system",
             "content": system_prompt + "\n\nDonne en sortie 'Passage A' ou 'Passage B', sans aucune autre justification."},
            {"role": "user", "content": user_text}
        ]

    def call_api(self, messages: list) -> str:
        data = {
            "model": self.model,
            "temperature": self.temperature,
            "messages": messages,
            "stream": False,
            "n": 1,
        }

        try:
            response = self.client.chat.completions.create(**data)
        except openai.InternalServerError:
            raise RuntimeError("Internal server error")
        except openai.APIStatusError as error:
            if error.status_code == 413:
                raise ValueError("Input too large")
            else:
                raise RuntimeError(error.message)

        if type(response) is str:
            raise RuntimeError(f"Wrong response type (got string) : {response}")

        try:
            return response.choices[0].message.content.strip()
        except Exception as e:
            print('response:', response)
            print(f"Error processing response: {e}")
            if (response and hasattr(response, 'object') and hasattr(
                    response, 'message'
            ) and response.object == "error"):
                if response.message.startswith("This model's maximum context length"):
                    raise ValueError("Input too large")
                else:
                    raise RuntimeError(response.message)
            else:
                raise RuntimeError("Invalid response from the API.")
