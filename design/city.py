"""Pictures and numbers of whole settlements without the game. From the project folder:
python -B tmoa-mods/cities/design/city.py map out.png 1 16
python -B tmoa-mods/cities/design/city.py view out.png town town_frontier 1 [span] [yaw] [pitch] [dx] [dz]
"""
import sys

from show import run

sys.exit(run('City', sys.argv[1:], '4G'))