# models/ (weights are git-ignored)
- `m1_ripeness.onnx` + `m1_ripeness.json`: M1 ripeness model loaded by the API (`SAWIT_MODEL`).
  - Shipped file: `m1-effb0-0.2-colab` (Colab run of `training/colab/sawitsense_m1_colab.ipynb`; D85 keeps it).
  - Metrics: `training/ripeness/m1_metrics_colab.json` (internal; never shown on screen, D51/S-27).
  - **Known gap (PASS_D70_P3 P3-m-4):** the shipped `m1_ripeness.json` was exported before the `test_n` fix
    (`train_m1.py` now writes it). The API tolerates the missing key: `/models?include_metrics=true` would return
    `n: null` with a note, and only once `serving_path_verified` is set (it is not). The per-split n is in
    `m1_metrics_colab.json`. A future re-export fixes it; do not hand-edit and do not commit the file.
- `m34_drone.onnx` + `m34_drone.json` (+ `m34_metrics.json`): M3/M4 drone detector (`SAWIT_DRONE_MODEL`), from
  `training/colab/m34_drone_yolo.ipynb` (see `training/colab/RUN_M34_ON_COLAB.md`).
- Rebuild a provisional CPU M1 locally (fallback only):
  ```bash
  python training/ripeness/train_m1.py --d2 data/raw/d2 --aug-passes 3 --finetune-epochs 4
  ```
