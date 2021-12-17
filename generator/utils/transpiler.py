import subprocess
from cms_auth.constants import (
    XML_ROOT_URL,
    HTML_ROOT_URL, 
    PATH_TO_TRANSPILER, 
    PATH_TO_TRANSPILER_COMPONENTS
)

def communicate_transpiler(input_path: str, output_path: str):
    
    
    proc = subprocess.Popen(f"./cms-transpiler \
        -i {input_path} \
        -o {output_path} \
        -f {input_path} \
        --header-spec {input_path} \
        -c {PATH_TO_TRANSPILER_COMPONENTS}",
        stdout=subprocess.PIPE, shell=True,
        cwd=PATH_TO_TRANSPILER
        ).stdout.read()             # Wait for the process to complete
    


def get_xml_path_from_html_path(html_path: str):
    
    _replaced_path = html_path.replace(HTML_ROOT_URL, XML_ROOT_URL)
    _replaced_path = _replaced_path.replace(".html", ".xml")
    return _replaced_path


def get_html_path_from_xml_path(html_path: str):
    
    _replaced_path = html_path.replace(XML_ROOT_URL, HTML_ROOT_URL)
    _replaced_path = _replaced_path.replace(".xml", ".html")
    return _replaced_path
