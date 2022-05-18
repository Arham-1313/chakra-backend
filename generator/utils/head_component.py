def get_head_component(title, description, search_keywords=''):
    """Returns head component in json format

    Args:
        title: title of xmlpage for which head component is returned
        description: description of xmlpage for which head component is returned
        search_keywords: search keywords of xmlpage for which head component is returned   
    """

    head_component = {'label': 'Head',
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
                          {
                              'label': 'Meta',
                              'name': 'keywords',
                              'content': search_keywords
                          },
                          {
                              'label': 'Meta',
                              'property': 'og:title',
                              'content': title
                          },
                          {
                              'label': 'Meta',
                              'property': 'og:description',
                              'content': description
                          },
                          {
                              'label': 'Meta',
                              'name': 'twitter:title',
                              'content': title
                          },
                          {
                              'label': 'Meta',
                              'name': 'twitter:description',
                              'content': description
                          }
                      ],
                      'title': title
                      }

    return head_component
