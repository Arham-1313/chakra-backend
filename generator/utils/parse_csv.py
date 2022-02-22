import pandas

def parse_csv(url):
    # We deal with utf-8 encoded csv files as well as empty row
    # data while reading the csv
    df = pandas.read_csv(url,dtype=str, encoding='ISO-8859-1').fillna('')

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
            table_row_json['children'].append({
                'label': 'TableValueCell',
                'innerText': str(row[column]*1)
            })
        
        table_json['children'].append(table_row_json)

    return table_json

