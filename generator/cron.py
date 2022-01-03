import subprocess
import os
from cms_generator.settings import BASE_DIR


def my_scheduled_job():
    sh_script = os.path.join(BASE_DIR, 'tmp_clear.sh')
    subprocess.call(['sh', sh_script])
