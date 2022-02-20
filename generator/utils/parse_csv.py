import pandas

def parse_csv(url):
    df = pandas.read_csv(url, encoding='ISO-8859-1')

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
                'innerText': str(column)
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

