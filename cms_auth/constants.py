from django.conf import settings

USER_ROLES = [('jos', 'Josh User'), ('nod', 'Node Maintainer'),
              ('pag', 'Page Maintainer')]
JOSH_USER = 'jos'
NODE_MAINTAINER = 'nod'
PAGE_MAINTAINER = 'pag'

ACTIONS = [('p', 'Published'), ('m', 'Modified')]
PUBLISHED = 'p'
MODIFIED = 'm'

XML_ROOT_URL = str(settings.BASE_DIR) + '/XML/IITR_WEBSITE'
HTML_ROOT_URL = str(settings.BASE_DIR) + '/HTML/IITR_WEBSITE'


TRANSPILER_PATH = "/home/kunal/cms_img/cms-transpiler/target/universal/cms-transpiler-0.1.0-SNAPSHOT/bin"
TRANSPILER_COMPONENTS_PATH = "/home/kunal/cms_img/cms-transpiler/components.json"
