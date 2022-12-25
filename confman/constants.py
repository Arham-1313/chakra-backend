URL_TYPES = [('fosu', 'Folder Short URL'), ('fsu', 'Faculty Short URL')]
FOLDER_SHORT_URL = 'fosu'
FACULTY_SHORT_URL = 'fsu'
PENDING_STATUS = 'pen'
APPROVED_STATUS = 'app'
DECLINED_STATUS = 'dec'
APPROVAL_STATUS_TYPES = [
    (PENDING_STATUS, "Pending"), (APPROVED_STATUS, 'Approved'), (DECLINED_STATUS, 'Declined')]
IITR_SHORTNAME = 'iitr'

# Email Template for Subdomain Request, Rejection and Approval Request
SUDBOMAIN_APPROVAL_SUBJECT = 'Approve Subdomain'
SUBDOMAIN_APPROVAL_TEMPLATE = '''
Approve Subdomain Template
'''
SUBDOMAIN_REJECTION_SUBJECT = 'Reject Subdomain'
SUBDOMAIN_REJECTION_TEMPLATE = '''
Reject Subdomain Template
'''
SUBDOMAIN_REQUEST_SUBJECT = 'Request Subdomain'
SUBDOMAIN_REQUEST_TEMPLATE = '''
Request Subdomain Template
'''

# Email Template for Shorturl Request, Rejection and Approval Request
SHORTURL_APPROVAL_SUBJECT = 'Approve Subdomain'
SHORTURL_APPROVAL_TEMPLATE = '''
Approve Subdomain Template
'''
SHORTURL_REJECT_SUBJECT = 'Reject Subdomain'
SHORTURL_REJECT_TEMPLATE = '''
Reject Subdomain Template
'''
SHORTURL_REQUEST_SUBJECT = 'Request Subdomain'
SHORTURL_REQUEST_TEMPLATE = '''
Request Subdomain Template
'''
