from elasticsearch import Elasticsearch

from django.core.exceptions import ValidationError

from chakra_backend import settings
from generator.utils.parse_xml import get_xml_keywords, get_description

INDEX_CONFIG = {
    "settings": {
        "index": {
            "max_ngram_diff": "12"
        },
        "analysis": {
            "analyzer": {
                "my_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": [
                        "lowercase"
                    ]
                },
                "my_stop_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": [
                        "lowercase",
                        "english_stop"
                    ]
                },
                "my_tokenized_analyzer": {
                    "type": "custom",
                    "tokenizer": "standard",
                    "filter": [
                        "lowercase",
                        "mynGram"
                    ]
                }
            },
            "filter": {
                "english_stop": {
                    "type": "stop",
                    "stopwords": "_english_"
                },
                "mynGram": {
                    "type": "ngram",
                    "min_gram": 3,
                    "max_gram": 15
                }
            }
        }
    },
    "mappings": {
        "properties": {
            "search_keywords": {
                "type": "text",
                "analyzer": "my_tokenized_analyzer"
            }
        }
    }
}
INDEX_NAME = 'xmlpages-000001'


def handle_exception(func):
    def inner(*args, **kwargs):
        try:
            return func(*args)
        except Exception as e:
            print(f"Elasticsearch errored out with {e}")
    return inner


class SearchClient:
    @handle_exception
    def __init__(self):
        self.es_client = Elasticsearch(
            [f'{settings.ELASTIC_SEARCH_URL}'],
            basic_auth=(settings.ELASTIC_USER, settings.ELASTIC_PASS)
        )
        assert self.es_client.ping()
        if self.es_client.indices.exists(index=INDEX_NAME):
            return

        self.es_client.indices.create(
            index=INDEX_NAME, body=INDEX_CONFIG
        )

    @handle_exception
    def add(self, xml_page) -> None:
        if xml_page.file is None:
            raise ValidationError(
                f"xml page {xml_page.id} is not published yet"
            )
        search_str = get_xml_keywords(xml_page.file.path)
        search_keywords = " ".join(list(set(search_str.split())))
        doc = {
            "search_keywords": search_keywords,
            "page_link": xml_page.link,
            "title": xml_page.title,
            "description": get_description(xml_page)
        }
        if self.es_client.exists(index=INDEX_NAME, id=xml_page.id):
            res = self.es_client.update(
                index=INDEX_NAME, id=xml_page.id, body={"doc": doc}
            )
        else:
            res = self.es_client.index(
                index=INDEX_NAME, id=xml_page.id, document=doc
            )

    @handle_exception
    def remove(self, xml_page) -> None:
        if xml_page.file is None:
            raise ValidationError(
                f"xml page {xml_page.id} is not published yet"
            )
        if not self.es_client.exists(index=INDEX_NAME, id=xml_page.id):
            return
        self.es_client.delete(index=INDEX_NAME, id=xml_page.id)
