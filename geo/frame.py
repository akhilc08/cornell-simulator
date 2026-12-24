"""The one coordinate frame. x east, y north, z up (NAVD88 metres), origin at the centre of McGraw Tower.
In glTF and three.js (Y up) a point is (x, z, -y)."""
LAT0, LON0 = 42.44757626, -76.48505048
PROJ = f"+proj=tmerc +lat_0={LAT0} +lon_0={LON0} +k=1 +x_0=0 +y_0=0 +ellps=GRS80 +units=m +no_defs"
CORE = (-1500, -1500, 2000, 1500)   # full-density region, metres: xmin, ymin, xmax, ymax
