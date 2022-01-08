import subprocess
from cms_auth.constants import (
    XML_ROOT_URL,
    HTML_ROOT_URL,
    TRANSPILER_PATH,
    TRANSPILER_COMPONENTS_PATH
)
from filemanager.models import Folder


def generate_html(input_path: str, output_path: str = None, write_stdout: bool = False):
    # TODO: Correct the path of the header, footer parameters
    if write_stdout:
        _process = subprocess.Popen(f"./cms-transpiler \
            --write-stdout \
            -i \'{input_path}\' \
            -o \'{output_path}\' \
            -f \'{output_path}\' \
            --header-spec \'{output_path}\' \
            -c \'{TRANSPILER_COMPONENTS_PATH}\'",
            stdout=subprocess.PIPE, shell=True,
            cwd=TRANSPILER_PATH
            )
        stdoutdata, stderrdata = _process.communicate()

        if _process.returncode != 0:
            raise "Error in generating html"

        return stdoutdata.decode('utf-8')

    else:
        _process = subprocess.Popen(f"./cms-transpiler \
            -i \'{input_path}\' \
            -o \'{output_path}\' \
            -f \'{input_path}\' \
            --header-spec \'{input_path}\' \
            -c \'{TRANSPILER_COMPONENTS_PATH}\'",
            stdout=subprocess.PIPE, shell=True,
            cwd=TRANSPILER_PATH
            )

        _process.communicate()
        if _process.returncode != 0:
            raise "Error in generating html"


def get_xml_path_from_html_path(html_path: str):

    _replaced_path = html_path.replace(HTML_ROOT_URL, XML_ROOT_URL)
    _replaced_path = _replaced_path.replace(".html", ".xml")
    return _replaced_path


def get_html_path_from_xml_path(html_path: str):

    _replaced_path = html_path.replace(XML_ROOT_URL, HTML_ROOT_URL)
    _replaced_path = _replaced_path.replace(".xml", ".html")
    return _replaced_path


def get_html_folder_from_xml_folder(xml_folder):
    # TODO: Think of a way to get corresponding html folder
    path = xml_folder.relative_path
    print(path)
    _replaced_path = path.replace("XML/", "HTML/")
    print(_replaced_path)
    print([folder for folder in Folder.objects.all(
    ) if folder.relative_path == _replaced_path])
    html_folder = [folder for folder in Folder.objects.all(
    ) if folder.relative_path == _replaced_path][0]
    return html_folder
