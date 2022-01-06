def get_new_json(title, description):
    """[summary]

    Args:
        title ([type]): [description]
        description ([type]): [description]
    """

    draft_json = {
        'label': 'HTML',
        'children': [
            {'label': 'Head',
             'children': [
                 {
                     'label': 'Meta',
                     'name': 'title',
                     'content': title
                 },
                 {
                     'label': 'Meta',
                     'name': 'description',
                     'content': description
                 },
                #  {
                #      'label': 'Meta',
                #      'name': 'viewport',
                #      'content': 'width=device-width, initial-scale=1.0'
                #  },
                 {
                     'label': 'Meta',
                     'name': 'keywords',
                     'content': ''
                 }
             ]},
            {'label': 'Body',
             'children': []
             }
        ]
    }

    return draft_json
