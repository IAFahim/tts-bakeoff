set -e
. /lab/app/setup/common.sh
venv omnivoice
torch_gpu omnivoice
add omnivoice torchaudio==2.9.1+cu128 --index-url "$CUDA_INDEX"
add omnivoice transformers==5.3.0 omnivoice==0.2.1 WeTextProcessing num2words
/lab/venvs/omnivoice/bin/python -c "import torch; assert '+cu128' in torch.__version__, torch.__version__; from omnivoice.utils.text import normalize_text; print(torch.__version__, normalize_text('The meeting moved to 3:30 pm on March 14th, so we have about 45 minutes left.', 'en'))"
