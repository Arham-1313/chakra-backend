from chakra_backend.settings import CONFMAN_BASE_URL

URL_TYPES = [('fosu', 'Folder Short URL'), ('fsu', 'Faculty Short URL')]
FOLDER_SHORT_URL = 'fosu'
FACULTY_SHORT_URL = 'fsu'
PENDING_STATUS = 'pen'
APPROVED_STATUS = 'app'
DECLINED_STATUS = 'dec'
APPROVAL_STATUS_TYPES = [
    (PENDING_STATUS, "Pending"), (APPROVED_STATUS, 'Approved'), (DECLINED_STATUS, 'Declined')]
IITR_SHORTNAME = 'iitr'

# Email Subjects for Subdomain Request, Rejection and Approval Request
SUDBOMAIN_APPROVAL_SUBJECT = '[no-reply] Subdomain Request Approved for {folder_name}'
SUBDOMAIN_REJECTION_SUBJECT = '[no-reply] Subdomain Request Rejected for {folder_name}'
SUBDOMAIN_REQUEST_SUBJECT = '[no-reply] Subdomain Request for {folder_name}'

# Email Subjects for Shorturl Request, Rejection and Approval Request
SHORTURL_APPROVAL_SUBJECT = '[no-reply] Shorturl Request Approved for {page_link}'
SHORTURL_REJECT_SUBJECT = '[no-reply] Shorturl Request Rejected for {page_link}'
SHORTURL_REQUEST_SUBJECT = '[no-reply] Shorturl Request for {page_link}'

REQUEST_FROM_CHOICES=[
    ('chakra','Chakra'),
    ('facApp','Faculty App')
]
