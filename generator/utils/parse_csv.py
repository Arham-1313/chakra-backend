import io
import re
from urllib.parse import parse_qs, urlparse

import pandas
import requests

from generator.constants import CSV_FETCH_TIMEOUT_SECONDS


def fetch_csv(url):
    gid = parse_qs(urlparse(url).query).get('gid', [''])[0]
    sheet = f'the Google Sheet (gid {gid})' if gid else 'the Google Sheet'
    try:
        response = requests.get(url, verify=False, timeout=CSV_FETCH_TIMEOUT_SECONDS)
        response.raise_for_status()
    except requests.Timeout as e:
        raise ValueError(
            f"Couldn't load {sheet} for a table: timed out after {CSV_FETCH_TIMEOUT_SECONDS}s. "
            'Check the link and try again.'
        ) from e
    except requests.RequestException as e:
        raise ValueError(f"Couldn't load {sheet} for a table. Check the link and try again.") from e
    return response.content


def markdown_url(markdown: str):
    regexp = r'^\[([^\]]+)\]\(([^\)]+)\)$'
    match = re.search(regexp, markdown)
    if match:
        return {'children': [{'label': 'TextLink', 'innerText': match.group(1), 'link': match.group(2)}]}
    return {'innerText': markdown}


def parse_csv(url):
    # We deal with utf-8 encoded csv files as well as empty row
    # data while reading the csv
    s = fetch_csv(url)
    df = pandas.read_csv(io.StringIO(s.decode('ISO-8859-1')))
    df = df.convert_dtypes()
    df = df.astype(str)
    df = df.replace('<NA>', '')
    columns = df.columns
    table_json = dict()
    table_json['label'] = 'Table'
    table_json['src'] = url
    table_json['innerText'] = ''
    table_json['children'] = list()

    table_column_json = dict()
    table_column_json['label'] = 'TableRow'
    table_column_json['children'] = []

    for column in columns:
        table_column_json['children'].append(
            {'label': 'TableHeadCell', 'innerText': str(column) if 'unnamed' not in str(column).lower() else ''}
        )
    table_json['children'].append(table_column_json)

    for _, row in df.iterrows():
        table_row_json = dict()
        table_row_json['label'] = 'TableRow'
        table_row_json['children'] = []

        for column in columns:
            text = str(row[column] * 1)
            addtional_fields = markdown_url(text)
            table_row_json['children'].append({'label': 'TableValueCell', **addtional_fields})

        table_json['children'].append(table_row_json)

    return table_json
