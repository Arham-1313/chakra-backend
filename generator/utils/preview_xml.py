def get_preview_xml(path: str):
    f = open(path)
    tmp_xml = f.read()
    tmp_xml = tmp_xml.replace('./assets', 'http://localhost:6969')
    return tmp_xml
