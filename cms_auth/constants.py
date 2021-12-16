from django.conf import BASE_DIR

USER_ROLES = [('jos', 'Josh User'), ('nod', 'Node Maintainer'),
              ('pag', 'Page Maintainer')]
JOSH_USER = 'jos'
NODE_MAINTAINER = 'nod'
PAGE_MAINTAINER = 'pag'

ACTIONS = [('p', 'Published'), ('m', 'Modified')]
PUBLISHED = 'p'
MODIFIED = 'm'

XML_ROOT_URL = BASE_DIR + '/XML/IITR_WEBSITE/'
HTML_ROOT_URL = BASE_DIR + '/HTML/IITR_WEBSITE/'