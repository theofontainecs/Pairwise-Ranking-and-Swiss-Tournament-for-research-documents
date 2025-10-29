from elasticsearch import Elasticsearch
from elastic_transport import ObjectApiResponse

from settings import get_settings


def get_publications(number_of_publications: int, start_from_id: list[str] = None) -> list[dict]:
    """
    Retrieves number_of_publications publications, starting from id start_from_id, ordered by ascending id
    """

    es = Elasticsearch(
        get_settings().elastic_url,
        basic_auth=(get_settings().elastic_user, get_settings().elastic_password),
        verify_certs=False,
        ssl_show_warn=False
    )

    search_results: ObjectApiResponse = es.search(
        index=get_settings().elastic_index_name,
        sort=["id:asc"],
        size=number_of_publications,
        search_after=start_from_id
    )

    return search_results["hits"]["hits"]
