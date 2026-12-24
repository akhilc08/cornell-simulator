"""Sun azimuth (degrees clockwise from north) and elevation at the campus, NOAA formulas. sun.py 2010-03-05 14:20 [-5]"""
import sys, math, datetime as dt
LAT, LON = 42.44757626, -76.48505048
def sun(t):
    """t: datetime in UTC"""
    jd = (t - dt.datetime(2000, 1, 1, 12)).total_seconds() / 86400; T = jd / 36525; r = math.radians; L0 = (280.46646 + T * (36000.76983 + T * .0003032)) % 360; M = 357.52911 + T * (35999.05029 - .0001537 * T); e = .016708634 - T * .000042037
    C = math.sin(r(M)) * (1.914602 - T * .004817) + math.sin(r(2 * M)) * .019993 + math.sin(r(3 * M)) * .000289; lam = L0 + C - .00569 - .00478 * math.sin(r(125.04 - 1934.136 * T)); eps = 23.4392911 - .0130042 * T + .00256 * math.cos(r(125.04 - 1934.136 * T)); dec = math.asin(math.sin(r(eps)) * math.sin(r(lam)))
    y = math.tan(r(eps / 2)) ** 2; eq = 4 * math.degrees(y * math.sin(2 * r(L0)) - 2 * e * math.sin(r(M)) + 4 * e * y * math.sin(r(M)) * math.cos(2 * r(L0)) - .5 * y * y * math.sin(4 * r(L0)) - 1.25 * e * e * math.sin(2 * r(M)))
    m = t.hour * 60 + t.minute + t.second / 60; H = r((m + eq + 4 * LON) / 4 - 180); el = math.asin(math.sin(r(LAT)) * math.sin(dec) + math.cos(r(LAT)) * math.cos(dec) * math.cos(H)); az = math.atan2(-math.sin(H), math.tan(dec) * math.cos(r(LAT)) - math.sin(r(LAT)) * math.cos(H)); return math.degrees(az) % 360, math.degrees(el)
def vec(az, el): a, e = math.radians(az), math.radians(el); return (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
if __name__ == "__main__":
    off = float(sys.argv[3]) if len(sys.argv) > 3 else -5; t = dt.datetime.fromisoformat(f"{sys.argv[1]}T{sys.argv[2]}") - dt.timedelta(hours=off); a, e = sun(t); print(f"azimuth {a:.2f} elevation {e:.2f}")
