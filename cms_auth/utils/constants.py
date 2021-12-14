from django.core.validators import RegexValidator

PATH_ROLES = [('josh', 'Josh User'), ('nmt', 'Node Maintainer'),
              ('pmt', 'Page Maintainer')]

ACTIONS = [('P', 'Published'), ('M', 'Modified'), ('D', 'Deleted')]

PATH_FILE_REGEX = RegexValidator(r'^[^\/]+\.html$')

FOLDER_REGEX = RegexValidator(
    r'^((\/)?)([A-z0-9-_+]+\/)*([A-z0-9]+((\.(html)))?)$')
