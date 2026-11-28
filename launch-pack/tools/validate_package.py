import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).with_name('validate_original_release.py')),run_name='__main__')
