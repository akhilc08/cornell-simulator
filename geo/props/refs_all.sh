#!/bin/bash
P="$GEO -u geo/props/refs.py"
while IFS='|' read -r slug q n; do echo "== $slug: $q"; $P "$slug" "$q" "$n"; sleep 4; done <<'L'
ezra|Ezra Cornell statue Cornell University|12
white|Andrew Dickson White statue Cornell|12
susp|Cornell suspension bridge|12
triph|Triphammer Falls|14
thurston|Thurston Avenue Bridge|10
stewart|Stewart Avenue Ithaca bridge|10
sackett|Beebe Lake Cornell|16
casc|Cascadilla gorge bridge Ithaca|14
warmem|War Memorial Cornell West Campus|10
quad|Arts Quad Cornell University|18
sundial|sundial Cornell University engineering|8
tcat|Tompkins Consolidated Area Transit bus|10
lamp|Cornell University night lamp path|10
bluelight|Cornell University blue light emergency phone|6
gate|Cornell Eddy Gate|8
college|College Avenue Bridge Collegetown Ithaca|8
L
echo REFS_DONE
