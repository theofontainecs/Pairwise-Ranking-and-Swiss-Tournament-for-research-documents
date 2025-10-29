from elasticsearch import Elasticsearch
from elastic_transport import ObjectApiResponse
from dotenv import load_dotenv
import os

load_dotenv()
ELASTIC_USER = os.getenv("ELASTIC_USER")
ELASTIC_PASSWORD = os.getenv("ELASTIC_PASSWORD")
INDEX_NAME = "produit07102024"


def get_publications(number_of_publications: int, start_from_id: list[str] = None) -> list[dict]:
    """
    Retrieves number_of_publications publications, starting from id start_from_id, ordered by ascending id
    """

    es = Elasticsearch(
        "https://rd-agri.fr:9200",
        basic_auth=(ELASTIC_USER, ELASTIC_PASSWORD),
        verify_certs=False,
        ssl_show_warn=False
    )

    search_results: ObjectApiResponse = es.search(
        index=INDEX_NAME,
        sort=["id:asc"],
        size=number_of_publications,
        search_after=start_from_id
    )

    return search_results["hits"]["hits"]
