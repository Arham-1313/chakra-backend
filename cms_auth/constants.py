from django.conf import settings

USER_ROLES = [('jos', 'Josh User'), ('nod', 'Node Maintainer'),
              ('pag', 'Page Maintainer')]
JOSH_USER = 'jos'
NODE_MAINTAINER = 'nod'
PAGE_MAINTAINER = 'pag'

ACTIONS = [('p', 'Published'), ('m', 'Modified')]
PUBLISHED = 'p'
MODIFIED = 'm'

XML_ROOT_URL = str(settings.BASE_DIR) + '/XML/'
HTML_ROOT_URL = str(settings.BASE_DIR) + '/HTML/'
JSOH_USER_FOLDER = 'JoshUsers'

TRANSPILER_PATH = "/home/cyborg/img/cms-transpiler/target/universal/cms-transpiler-0.1.0-SNAPSHOT/bin"
TRANSPILER_COMPONENTS_PATH = "/home/cyborg/img/cms-transpiler/components.json"
