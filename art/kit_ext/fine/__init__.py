"""Fine parts for landmarks. In a building file:  from kit_ext import fine   ...   fine.finish(b)      See docs/notes/fine-parts.md."""
from . import core
from .core import BLACK_, BRASS, STEEL, carved, erase, inside, lay, mortar, panel, relief, sculpt, tone
from .doors import FineDoor, door, notices, pull
from .windows import FineWindow, better, casement, fixed, guard, sash
from .services import bell, cable, camera, conduit, fdc, jbox, knox, lamp, louvre, meter, plaque, reader, tap, vent
from .roof import aerial, ahu, downpipe, fan, flashing, gutter, hatch, ladder, lightning, pot, ridge_tiles, rod, roof_rail, scupper, snow_guards
from .steps import cheek_wall, grating, handrail, scraper, steps, wallrail, well
from .finish import Busy, better_door, finish, lay_all
