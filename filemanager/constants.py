PDF = '.pdf'
CSV = '.csv'
XLSX = '.xlsx'
DOCX = '.docx'
MP4 = '.mp4'
MKV = '.mkv'
ZIP = '.zip'

WEBSITE_UPLOADABLE_FILES = (PDF, CSV, XLSX, DOCX, MP4, MKV, ZIP)

# File types a zip may unpack into a static folder.
STATIC_ARCHIVE_FILES = WEBSITE_UPLOADABLE_FILES + (
    '.doc',
    '.xls',
    '.ppt',
    '.pptx',
    '.txt',
    '.jpg',
    '.jpeg',
    '.png',
    '.gif',
    '.webp',
    '.bmp',
    '.ico',
    '.avif',
)

PDF_MIME = 'application/pdf'
DOCX_MIME = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
MP4_MIME = 'video/mp4'
MKV_MIME = 'video/x-matroska'
ZIP_MIME = 'application/zip'
