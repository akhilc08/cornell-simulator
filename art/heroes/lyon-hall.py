"""Lyon Hall, 1928, Charles Z. Klauder: the northern of the twin halls at the War Memorial. The Army Tower at its corner belongs to war-memorial.py.

Counted from photographs (data/refs/lyon-hall 01, 02, 05, 10, 12), aerials and lidar. Metres in the axes of the memorial, z above 212.13.
  Court side, S  4 bays. Bay 1: stone gable over a 2-light attic window, two-storey 2-light window with cusped panel. Bays 2, 3: 3-light attic windows that
                 break the eave under a limestone cornice, two-storey 3-light windows with shields, 3-light windows at the ground, a lead dormer over each.
                 Bay 4 in the corner by the tower: 0.75 m forward, gabled, two tall 2-light windows, plank door. 3 downpipes with green hoppers.
  West gable, W  slit, 3-light, 2-light and 1-light, two-storey 2-light, 3-light, a low window in the basement. Buttress at each corner.
  Road gable, E  cross slit, 3-light, two rows of two 3-lights, stone panel, big 3-light window with a transom, pointed plank door with inscription and lantern.
  North side     two large stone gables (lidar: x -6.1 and 1.7, ridge 16.1), two attic windows west of them (aerials 2007, 2018, 2023).
  Roof           54 degrees, eave 11.1, ridge 17.85, raised gable to the road, nearly flat strip beside the tower (lidar 13 degrees).
Guessed: every opening on the north side below the attic, the basement openings to the west."""
import os
from kit import *
from kit_ext import west_a as wa

M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit_ext', 'west_a_measure', 'lyon-hall.json')
INFO = dict(slug='lyon-hall', name='Lyon Hall', osm=[648333227], year=1928, old=True, rotation=1.27, measure=M, corner='sw')
O = (-3.6, 30.55)


def build(b):
    wa.style(b); pl = wa.Place(False, O); m, r = wa.hall(b, pl)
