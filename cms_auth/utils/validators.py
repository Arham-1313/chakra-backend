from django.core.validators import RegexValidator

PATH_FILE_REGEX = RegexValidator(r'^[^\/]+\.html$')

FOLDER_FILE_REGEX = RegexValidator(
    r'^((\/)?)([A-z0-9-_+]+\/)*([A-z0-9]+((\.(html)))?)$')
