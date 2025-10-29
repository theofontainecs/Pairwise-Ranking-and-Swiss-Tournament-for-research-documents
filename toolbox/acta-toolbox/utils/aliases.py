import json
import os
from dotenv import load_dotenv

load_dotenv()
CRITERIAS_PATH = os.getenv('CRITERIAS_PATH')


def get_aliases(json_file_path=CRITERIAS_PATH):
    with open(json_file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    aliases = []

    for criterion in data.get('critères', []):
        for sub_criterion in criterion.get('sous_critères', []):
            alias = sub_criterion.get('alias')
            aliases.append(alias)
    return aliases


def extract_alias_prompt_mapping(json_file_path=CRITERIAS_PATH):
    # return dictionnary : {alias: (prompt_system, question)}
    with open(json_file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    alias_to_prompt = {}

    for criterion in data.get('critères', []):
        for sub_criterion in criterion.get('sous_critères', []):
            alias = sub_criterion.get('alias')
            prompt_system = sub_criterion.get('prompt_system', '')
            question = sub_criterion.get('question', '')
            if alias:
                alias_to_prompt[alias] = (prompt_system, question)

    return alias_to_prompt


def extract_alias_weight_mapping(json_file_path):
    # return dictionnary : {alias: weight}
    with open(json_file_path, 'r', encoding='utf-8') as file:
        data = json.load(file)

    alias_to_weight = {}

    for criterion in data.get('critères', []):
        for sub_criterion in criterion.get('sous_critères', []):
            alias = sub_criterion.get('alias')
            weight = sub_criterion.get('poids', 1.0)  # Valeur par défaut si non spécifiée
            if alias:
                alias_to_weight[alias] = float(weight)

    return alias_to_weight
