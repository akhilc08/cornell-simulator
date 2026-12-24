#!/bin/bash
set -e
mkdir -p ~/opt/bin && curl -sSL https://micro.mamba.pm/api/micromamba/linux-64/latest | tar xj -C ~/opt bin/micromamba
export MAMBA_ROOT_PREFIX=~/opt/mamba
~/opt/bin/micromamba create -y -q -n geo -c conda-forge python=3.12 pdal python-pdal gdal rasterio shapely geopandas pyproj scipy numpy scikit-image opencv scikit-learn trimesh networkx rtree lxml requests tqdm pillow matplotlib-base numba laspy lazrs-python mapbox_earcut >/dev/null
~/opt/mamba/envs/geo/bin/pip install -q mitsuba fast-simplification pyfqmr embreex xatlas manifold3d DracoPy pygltflib 2>&1 | tail -2
~/opt/mamba/envs/geo/bin/python -c "import pdal,rasterio,shapely,mitsuba,cv2,trimesh; print('geo ok', mitsuba.__version__, mitsuba.variants()[:8])"; echo GEO_DONE
