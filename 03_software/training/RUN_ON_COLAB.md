# Run M1 (ripeness) training on Google Colab (stakeholder step with the software coach; D70b, D74)

> Internal build doc (D20). Full M1 training runs **only on a Colab T4 GPU** (D74). **Run done (13 Dec 2026):** model `m1-effb0-0.2-colab` is in `models/` (git-ignored) and its metrics are in `training/ripeness/m1_metrics_colab.json` (internal test only). Use this guide again only to retrain.
> The drone model (M3/M4) has its own guide: `training/colab/RUN_M34_ON_COLAB.md`.
> Kaggle (`RUN_ON_KAGGLE.md`) remains the alternative for M1.

**Time:** about 45–75 minutes the first time (download 5–15 min, training 25–45 min, export and evaluation 2–5 min). Re-runs are faster because the datasets are cached on Drive.

## Steps
1. Open https://colab.research.google.com → **File → Upload notebook** → `03_software/training/colab/sawitsense_m1_colab.ipynb`.
2. **Runtime → Change runtime type → T4 GPU → Save.** The first cell stops with "No GPU attached" if you skip this. The free tier does not always have a GPU; if none is available, try again later.
3. **Runtime → Run all.** Allow Google Drive access when asked. Everything is saved under `MyDrive/sawitsense/`:
   - `data/` holds the dataset zips (downloaded once);
   - `runs/m1/` holds checkpoints;
   - `outputs/m1/` holds the results.
4. Keep the browser tab open. If Colab disconnects, reconnect and **Run all** again. The downloads are reused and training continues from the last checkpoint. To start from scratch, delete `MyDrive/sawitsense/runs/m1/`.
5. Cell 5 (dry run) prints the class counts per split before training starts. Expect D1 train/val/test with four classes and D2 as the test set.
6. When it finishes, take the 3 files from `MyDrive/sawitsense/outputs/m1/` (or from the downloads of the last cell):
   - copy `m1_ripeness.onnx` and `m1_ripeness.json` into `03_software/models/` (git-ignored; packed into the Azure zip by `deploy/make_package.sh`);
   - copy `m1_metrics.json` to `03_software/training/ripeness/m1_metrics_colab.json` and commit it (small).
7. Restart the backend. `/api/v1/health` should show `ripeness_model: "m1-effb0-0.2-colab"`.

## If something goes wrong
| Problem | Fix |
|---|---|
| Cell 4 stops with `Download of d1.zip failed (curl exit 22; Mendeley often answers 403 to scripts)` | Expected: Mendeley blocks scripted downloads (HTTP 403). In a browser, open https://data.mendeley.com/datasets/424y96m6sw/1, click **Download All**, rename the file to `d1.zip` and upload it to `MyDrive/sawitsense/data/d1.zip`. Run cell 4 again (it prints `cached …/d1.zip`), then the rest. The same message for `d2.zip` means the Zenodo link failed: download it from the URL the message prints and upload it as `MyDrive/sawitsense/data/d2.zip` |
| D1 download very slow | Same fix: browser download, upload to `MyDrive/sawitsense/data/d1.zip` |
| `D1 checksum mismatch` | The uploaded file is not the expected D1 zip (the cell checks SHA-256 `c3cf88db…ebde0c5`). Delete `MyDrive/sawitsense/data/d1.zip`, download it again in the browser, upload it, and run again |
| Out of GPU memory | In cell 6, add `--bs 16` |
| Dry run shows only 3 classes or an empty train split | Stop and send the cell output to the software member (dataset layout changed) |

## Honesty rules (D51, S-27)
The metrics printed in the last cells are **internal test figures, not field results**. They are not shown on the dashboard or quoted in the presentation until SW Verification reproduces them through the serving path.
