#!/bin/bash
# Reconstruction environments for the darkroom machine, kept under ~/opt so nothing else is disturbed.
#   splat: PyTorch (CUDA 13.5, matching the system compiler) and gsplat built from source
#   sfm:   pycolmap with CUDA 12 wheels, kept apart because it drags in an older PyTorch
set -e
export MAMBA_ROOT_PREFIX=~/opt/mamba
MM=~/opt/bin/micromamba; E=~/opt/mamba/envs/splat; S=~/opt/mamba/envs/sfm
rm -rf $E; $MM create -y -q -n splat -c conda-forge python=3.12 ninja >/dev/null
P="$E/bin/python -m pip install -q --no-input"
$P torch torchvision --index-url https://download.pytorch.org/whl/cu135
$E/bin/python -m pip freeze | grep -i -E "^(torch|torchvision)==" > ~/opt/torch.pin; cat ~/opt/torch.pin
$P -c ~/opt/torch.pin --extra-index-url https://download.pytorch.org/whl/cu135 numpy scipy opencv-python-headless pillow tqdm transformers accelerate timm einops plyfile laspy lazrs pyproj rasterio shapely scikit-image scikit-learn lpips jaxtyping rich imageio kornia matplotlib numba setuptools wheel
$E/bin/python -c "import torch; print('torch', torch.__version__, torch.version.cuda, torch.cuda.is_available(), torch.cuda.get_device_name(0))"
export CUDA_HOME=/usr/local/cuda-13.5 PATH=$E/bin:/usr/local/cuda-13.5/bin:$PATH TORCH_CUDA_ARCH_LIST=8.6 MAX_JOBS=16
mkdir -p ~/opt/src && cd ~/opt/src
[ -d gsplat ] || git clone -q --recursive https://github.com/nerfstudio-project/gsplat.git
cd gsplat && git log -1 --format='gsplat %h %cd'
$P -c ~/opt/torch.pin --no-build-isolation -e .
$E/bin/python -c "
import torch, gsplat
from gsplat import rasterization
m=torch.rand(1000,3,device='cuda')*2-1; m[:,2]+=4
q=torch.rand(1000,4,device='cuda'); s=torch.full((1000,3),.05,device='cuda'); o=torch.rand(1000,device='cuda'); c=torch.rand(1000,3,device='cuda')
K=torch.tensor([[300,0,150],[0,300,150],[0,0,1.]],device='cuda')[None]
r,a,i=rasterization(m,q,s,o,c,torch.eye(4,device='cuda')[None],K,300,300)
print('gsplat', gsplat.__version__, r.shape, float(r.mean()))"
echo SPLAT_ENV_DONE
[ -x $S/bin/python ] || $MM create -y -q -n sfm -c conda-forge python=3.12 >/dev/null
$S/bin/python -m pip install -q --no-input pycolmap-cuda12 pyceres numpy scipy opencv-python-headless pillow tqdm pyproj laspy lazrs rasterio shapely
$S/bin/python -c "import pycolmap; print('pycolmap', pycolmap.__version__, pycolmap.has_cuda)"
echo ENV_DONE
# The system CUDA carries another cuDNN build, so PyTorch must find its own first: run Python through ~/opt/bin/sp (splat) and ~/opt/bin/sf (sfm)
mkdir -p ~/opt/bin
printf '#!/bin/bash\nE=~/opt/mamba/envs/splat\nexport LD_LIBRARY_PATH=$E/lib/python3.12/site-packages/nvidia/cudnn/lib CUDA_HOME=/usr/local/cuda-13.5 PATH=$E/bin:/usr/local/cuda-13.5/bin:$PATH\nexec $E/bin/python "$@"\n' > ~/opt/bin/sp
printf '#!/bin/bash\nunset LD_LIBRARY_PATH\nexec ~/opt/mamba/envs/sfm/bin/python "$@"\n' > ~/opt/bin/sf
chmod +x ~/opt/bin/sp ~/opt/bin/sf
