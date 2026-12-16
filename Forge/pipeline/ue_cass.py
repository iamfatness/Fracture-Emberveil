"""Import the original Cass rig using the shared review skeleton."""
from pathlib import Path
import runpy

runpy.run_path(str(Path(__file__).with_name("ue_sera.py")))["run"](cass=True)
