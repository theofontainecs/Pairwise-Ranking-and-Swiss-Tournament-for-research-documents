from abc import ABC, abstractmethod
import requests
import json
from mistralai import Mistral
from openai import OpenAI
from dotenv import load_dotenv
import os

load_dotenv()


# TODO merge classes into openai one

class LLMComparatorAPI(ABC):
    def __init__(self, api_key: str, model: str, temperature: float = 0.15):
        self.api_key = api_key
        self.model = model
        self.temperature = temperature

    @abstractmethod
    def call_api(self, messages: list) -> str:
        """Effectue un appel API et retourne la réponse du modèle"""
        pass

    @abstractmethod
    def build_prompt(self, system_prompt: str, question: str, passage_A: str, passage_B: str) -> list:
        """Construit le prompt selon le modèle de l'API"""
        pass


class AlbertAPI(LLMComparatorAPI):
    def __init__(self, api_key: str, model: str = "albert-large", temperature: float = 0.15):
        super().__init__(api_key, model, temperature)
        self.url = "https://albert.api.etalab.gouv.fr/v1/chat/completions"
        self.headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }

    def build_prompt(self, system_prompt: str, question: str, passage_A: str, passage_B: str) -> list:
        user_text = (
            f"Etant donné la question suivante : {question}, compare les deux passages suivants :\n\n"
            f"Passage A : {passage_A}\n\n"
            f"Passage B : {passage_B}\n\n"
            "Donne en sortie 'Passage A' ou 'Passage B' sans aucune autre justification."
        )
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": [{"type": "text", "text": user_text}]}
        ]

    def call_api(self, messages: list) -> str:
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": self.temperature
        }
        response = requests.post(self.url, headers=self.headers, data=json.dumps(payload))
        if response.status_code != 200:
            raise Exception(f"Request failed: {response.status_code} - {response.text}")
        return response.json()["choices"][0]["message"]["content"]


class MistralAPI(LLMComparatorAPI):
    def __init__(self, api_key: str, model: str = "mistral-large-latest", temperature: float = 0.15):
        super().__init__(api_key, model, temperature)
        self.client = Mistral(api_key=api_key)

    def build_prompt(self, system_prompt: str, question: str, passage_A: str, passage_B: str) -> list:
        user_text = (
            f"Étant donné la question suivante : {question}, compare les deux passages suivants :\n\n"
            f"Passage A : {passage_A}\n\n"
            f"Passage B : {passage_B}\n\n"
            "Donne en sortie 'Passage A' ou 'Passage B' sans aucune autre justification."
        )
        return [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": [{"type": "text", "text": user_text}]}
        ]

    def call_api(self, messages: list) -> str:
        chat_response = self.client.chat.complete(
            model=self.model,
            messages=messages,
            temperature=self.temperature,
        )
        return chat_response.choices[0].message.content


class AristoteAPI(LLMComparatorAPI):
    def __init__(self, model: str = "casperhansen/llama-3.3-70b-instruct-awq", temperature: float = 0.15,
                 base: str = "https://dispatcher-preprod.kubic.aristote.centralesupelec.fr/v1"):
        API_KEY = os.getenv('ARISTOTE_API_KEY')
        self.client = OpenAI(api_key=API_KEY, base_url=base)
        super().__init__(API_KEY, model, temperature)

    def build_prompt(self, system_prompt: str, question: str, passage_A: str, passage_B: str) -> list:
        user_text = (
            f"Étant donné la question suivante : {question}, compare les deux passages suivants.\n\n"
            f"<PassageA>{passage_A}</PassageA>\n\n"
            f"<PassageB>{passage_B}</PassageB>\n\n"
            "Bien sûr, le passage le plus pertinent est :"
        )
        return [
            {"role": "system",
             "content": system_prompt + "\n\nDonne en sortie 'Passage A' ou 'Passage B' sans aucune autre justification."},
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
        response = self.client.chat.completions.create(**data)
        return response.choices[0].message.content.strip()


class Comparator:
    def __init__(self, llm_api: LLMComparatorAPI):
        self.llm_api = llm_api

    def compare(self, system_prompt: str, question: str, passage_A: str, passage_B: str) -> tuple:
        messages_1 = self.llm_api.build_prompt(system_prompt, question, passage_A, passage_B)
        messages_2 = self.llm_api.build_prompt(system_prompt, question, passage_B, passage_A)

        res1 = self.llm_api.call_api(messages_1)
        res2 = self.llm_api.call_api(messages_2)

        if res1 == "Passage A" and res2 == "Passage B":
            return 1.0, 0.0
        elif res1 == "Passage B" and res2 == "Passage A":
            return 0.0, 1.0
        elif res1 == res2:
            return 0.5, 0.5
        else:
            raise ValueError(f"Incohérence dans les réponses : '{res1}' vs '{res2}'")
