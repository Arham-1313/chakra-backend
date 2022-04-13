import pandas
import re
import requests
import io


def markdown_url(markdown: str):
    regexp = '^\[([^\]]+)\]\(([^\)]+)\)$'
    match = re.search(regexp, markdown)
    if match:
        return {
            'children': [{
                'label': 'TextLink',
                'innerText': match.group(1),
                'link': match.group(2)
            }]
        }
    return {
        'innerText': markdown
    }


def parse_csv(url):
    # We deal with utf-8 encoded csv files as well as empty row
    # data while reading the csv
    s = requests.get(url, verify=False).content
    # df = pandas.read_csv(url, dtype=str, encoding='ISO-8859-1').fillna('')
    df = pandas.read_csv(io.StringIO(s.decode('ISO-8859-1'))).fillna('')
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
            {
                'label': 'TableHeadCell',
                'innerText': str(column) if 'unnamed' not in str(column).lower() else ''
            }
        )
    table_json['children'].append(table_column_json)

    for _, row in df.iterrows():
        table_row_json = dict()
        table_row_json['label'] = 'TableRow'
        table_row_json['children'] = []

        for column in columns:
            text = str(row[column]*1)
            addtional_fields = markdown_url(text)
            table_row_json['children'].append({
                'label': 'TableValueCell',
                **addtional_fields
            })

        table_json['children'].append(table_row_json)

    return table_json
