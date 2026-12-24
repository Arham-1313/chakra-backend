from hashlib import sha256


def page_version(xml_page):
    """A fingerprint of the XML the editor is given for a page: its draft, or else its published file.

    It changes whenever that XML does, whoever wrote it and by whichever route, so a save can tell
    whether the page is still the one its editor opened. None for a page with no XML to read.
    """
    source = xml_page.draft_file or xml_page.file
    if source is None:
        return None
    try:
        with open(source.path, 'rb') as handle:
            return sha256(handle.read()).hexdigest()
    except FileNotFoundError:
        return None
