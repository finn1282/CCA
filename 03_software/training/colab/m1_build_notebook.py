"""Build the Colab notebook for M1 (sawitsense_m1_colab.ipynb) from train_m1.py + src/app/preprocess.py.

Usage (from 03_software/):  python training/colab/m1_build_notebook.py
Re-run after editing train_m1.py or preprocess.py so the embedded copies stay identical.
Adapted from training/kaggle/build_notebook.py: Colab paths, Google Drive cache + checkpoints, resume,
GPU required (D74: no CPU training; the notebook stops if no GPU is attached).
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = (HERE.parent / "ripeness" / "train_m1.py").read_text()
PREPROCESS = (HERE.parents[1] / "src" / "app" / "preprocess.py").read_text()
# Same verified dataset sources as the Kaggle notebook
D1_URL = "https://data.mendeley.com/public-files/datasets/424y96m6sw/files/cae49a93-5785-4873-a347-bff2a276f62c/file_downloaded"
D1_SHA = "c3cf88db3194fedd24894a35e27fada3841977e1a09a405a4e064db02ebde0c5"
D2_URL = "https://zenodo.org/api/records/11114885/files/MunirahRosbi/Outdoor-Tenera-Oil-Palm-Fruit-Image-v1.zip/content"
VERSION = "m1-effb0-0.2-colab"
EPOCHS = 8


def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text}


def code(text):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": text}


cells = [
    md("# SawitSense: M1 FFB ripeness training (Google Colab, T4 GPU)\n"
       "Trains EfficientNet-B0 on **D1** Kamal et al. (2024, CC BY 4.0, Indonesia) and tests on **D2** Rosbi (2024, CC BY 4.0, Malaysia), "
       "with the D2 train/test duplicate removal (dHash) and the serving-path evaluation through the exported ONNX.\n\n"
       "1. **Runtime → Change runtime type → T4 GPU** (the first cell stops if there is no GPU).\n"
       "2. **Runtime → Run all.** Allow Google Drive access when asked.\n"
       "3. If Colab disconnects, reconnect and **Run all** again: downloads are cached and training resumes from the last checkpoint "
       "in `MyDrive/sawitsense/runs/m1/`. Delete that folder to start from scratch.\n\n"
       "Outputs: `MyDrive/sawitsense/outputs/m1/` → `m1_ripeness.onnx`, `m1_ripeness.json`, `m1_metrics.json`. "
       "Expected time: ≈ 45–75 min the first time."),
    code("# 1. GPU check: no silent CPU fallback (D74)\n"
         "import subprocess, torch\n"
         "if not torch.cuda.is_available():\n"
         "    raise SystemExit('No GPU attached. Runtime > Change runtime type > T4 GPU, then Runtime > Run all.')\n"
         "print('GPU:', torch.cuda.get_device_name(0))\n"
         "subprocess.run(['nvidia-smi', '-L'])"),
    code("# 2. Google Drive: persistent cache, checkpoints and outputs\n"
         "from google.colab import drive\n"
         "drive.mount('/content/drive')\n"
         "import pathlib\n"
         "ROOT = pathlib.Path('/content/drive/MyDrive/sawitsense')\n"
         "CACHE, CKPT, OUT = ROOT / 'data', ROOT / 'runs' / 'm1', ROOT / 'outputs' / 'm1'\n"
         "for d in (CACHE, CKPT, OUT): d.mkdir(parents=True, exist_ok=True)\n"
         "WORK = pathlib.Path('/content/work'); WORK.mkdir(exist_ok=True)\n"
         "print(ROOT, '->', sorted(p.name for p in ROOT.iterdir()))"),
    code("# 3. Packages (torch/torchvision are preinstalled on Colab)\n"
         "subprocess.run('pip -q install onnx onnxscript onnxruntime', shell=True, check=True)"),
    code("# 4. Datasets: download once into the Drive cache (or upload d1.zip / d2.zip there by hand), extract to local disk\n"
         "import hashlib, zipfile\n"
         f"D1_URL = '{D1_URL}'\nD1_SHA = '{D1_SHA}'\nD2_URL = '{D2_URL}'\n"
         "MANUAL = {'d1.zip': 'https://data.mendeley.com/datasets/424y96m6sw/1', 'd2.zip': D2_URL}\n"
         "def fetch(url, dst):\n"
         "    if dst.exists() and dst.stat().st_size > 1_000_000:\n"
         "        print('cached', dst); return dst\n"
         "    tmp = dst.with_suffix('.part')\n"
         "    r = subprocess.run(['curl', '-sSL', '--fail', '--retry', '5', '-C', '-', '-o', str(tmp), url])\n"
         "    if r.returncode != 0 or not zipfile.is_zipfile(tmp):\n"
         "        tmp.unlink(missing_ok=True)\n"
         "        raise SystemExit(f'Download of {dst.name} failed (curl exit {r.returncode}; Mendeley often answers 403 to scripts). '\n"
         "                         f'Download it in a browser from {MANUAL[dst.name]} and upload it to MyDrive/sawitsense/data/{dst.name}, then run this cell again.')\n"
         "    tmp.replace(dst); return dst\n"
         "d1 = fetch(D1_URL, CACHE / 'd1.zip')\n"
         "h = hashlib.sha256()\n"
         "with open(d1, 'rb') as f:\n"
         "    for b in iter(lambda: f.read(1 << 20), b''): h.update(b)\n"
         "assert h.hexdigest() == D1_SHA, ('D1 checksum mismatch: delete MyDrive/sawitsense/data/d1.zip, download it in a browser '\n"
         "                                 'from https://data.mendeley.com/datasets/424y96m6sw/1, upload it there and run again')\n"
         "d2 = fetch(D2_URL, CACHE / 'd2.zip')\n"
         "assert zipfile.is_zipfile(d2), 'd2.zip is not a zip (an HTML error page?): delete it and run again'\n"
         "DATA = pathlib.Path('/content/data')\n"
         "for z, out in ((d1, DATA / 'd1'), (d2, DATA / 'd2')):\n"
         "    if not out.exists():\n"
         "        zipfile.ZipFile(z).extractall(out)\n"
         "for inner in (DATA / 'd1').rglob('*.zip'):   # D1 contains nested zips\n"
         "    if not inner.with_suffix('').exists():\n"
         "        zipfile.ZipFile(inner).extractall(inner.with_suffix(''))\n"
         "subprocess.run('du -sh /content/data/*', shell=True)"),
    code("%%writefile /content/work/preprocess.py\n" + PREPROCESS),
    code("%%writefile /content/work/train_m1.py\n" + SCRIPT),
    code("# 5. Dry run: check the splits before spending GPU time\n"
         "!cd /content/work && python train_m1.py --d1 /content/data/d1 --d2 /content/data/d2 --dry-run"),
    code(f"# 6. Train (resumes from Drive checkpoints after a disconnect)\n"
         f"!cd /content/work && python train_m1.py --d1 /content/data/d1 --d2 /content/data/d2 --device cuda --require-gpu "
         f"--finetune-epochs {EPOCHS} --workers 2 --out /content/out --ckpt-dir {{CKPT}} --resume --version {VERSION}"),
    code("# 7. Save outputs to Drive and show the results (internal test figures; not shown on the dashboard by default)\n"
         "import json, shutil\n"
         "for n in ('m1_ripeness.onnx', 'm1_ripeness.json', 'm1_metrics.json'):\n"
         "    shutil.copy2(f'/content/out/{n}', OUT / n)\n"
         "m = json.load(open(OUT / 'm1_metrics.json'))\n"
         "for k, v in {**m, **m.get('serving_path', {})}.items():\n"
         "    if isinstance(v, dict) and 'accuracy' in v:\n"
         "        print(f\"{k:40s} acc={v['accuracy']:.3f} macroF1={v['macro_f1_present_classes']:.3f} n={v['n']}\")\n"
         "print('saved to', OUT, sorted(p.name for p in OUT.iterdir()))"),
    code("# 8. Optional: download the three files to this computer (or take them from Google Drive)\n"
         "from google.colab import files\n"
         "for n in ('m1_ripeness.onnx', 'm1_ripeness.json', 'm1_metrics.json'):\n"
         "    files.download(str(OUT / n))"),
]

nb = {"cells": cells, "metadata": {"accelerator": "GPU", "colab": {"provenance": [], "gpuType": "T4"},
                                   "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
(HERE / "sawitsense_m1_colab.ipynb").write_text(json.dumps(nb, indent=1) + "\n")
print("wrote", HERE / "sawitsense_m1_colab.ipynb")
