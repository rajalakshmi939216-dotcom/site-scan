# Integrating a Trained AI Model in SiteScan

By default, SiteScan runs in **Demonstration Mode (Heuristic Visual Analysis)** because no trained model weights file is bundled in this repository. In Demonstration Mode:
- Visual metrics are calculated directly from uploaded images using Pillow + NumPy.
- No fake prediction confidence percentages are shown (`confidence_score` is `null`).
- Every result is clearly labelled as a demonstration estimate.

## How to Plug In a Trained Model

1. Train or obtain a 3-class post-disaster building damage model (recommended datasets: **xBD**, **DisasterM3**, or **RescueNet**).
   Class order:
   - `0`: `No Visible Damage`
   - `1`: `Moderate Visible Damage`
   - `2`: `Severe Visible Damage`
2. Export your trained weights to one of the filenames detected by `models/classifier.py`:
   - `models/damage_model.onnx` (recommended — lightweight via `onnxruntime`)
   - `models/damage_model.keras` or `models/damage_model.h5`
   - `models/damage_model.pt` or `models/damage_model.pth`
   Or set the `SITESCAN_MODEL_PATH` environment variable.
3. Implement `_predict_with_trained_model()` in `models/classifier.py` to:
   - Preprocess the image to match your model's input dimensions and normalization.
   - Compute softmax probabilities across the 3 classes.
   - Return `confidence_supported: True`, `confidence_score: round(max_prob * 100, 1)`, and `is_demo_mode: False`.

Once enabled, the SiteScan UI will automatically display the model name and prediction confidence percentage.
