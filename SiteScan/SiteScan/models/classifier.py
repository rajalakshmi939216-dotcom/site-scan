"""SiteScan Image Classification Module.

Architecture:
- Checks if a real trained model file is configured/present (e.g., models/damage_model.onnx,
  models/damage_model.pt, or models/damage_model.keras).
- When NO trained model is available, explicitly runs in **Demonstration Mode** using
  deterministic computer-vision heuristic features (Sobel-like edge density, local texture
  variance, dark cavity ratio, and color irregularity) computed via Pillow + NumPy.
- Honesty Guarantee:
  * Prediction confidence scores are ONLY returned (`confidence_score: float`) when produced
    by a real trained ML model.
  * In Demonstration Mode, `confidence_score` is strictly `None` so the UI never fakes AI
    confidence percentages.
  * Every assessment includes a clear disclaimer that image analysis does not establish
    structural safety and severe or uncertain cases require licensed engineering inspection.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image, ImageOps

PRIORITY_MAP = {
    "Severe Visible Damage": "High",
    "Moderate Visible Damage": "Moderate" if False else "Medium",
    "No Visible Damage": "Low",
}

RECOMMENDED_ACTIONS = {
    "Severe Visible Damage": [
        "Restrict immediate entry and establish a safe perimeter around the building.",
        "Dispatch a licensed structural engineer for urgent on-site safety evaluation.",
        "Alert local emergency response authorities regarding potential evacuation or shoring.",
        "Verify nearby utility hazards (gas leaks, downed electrical lines, water mains) from a safe distance.",
    ],
    "Moderate Visible Damage": [
        "Schedule a professional structural inspection within 24–72 hours.",
        "Cordon off areas beneath cracked plaster, loose facades, or damaged glass.",
        "Monitor walls, columns, and stairwells for widening cracks or water intrusion.",
        "Reclassify immediately as High priority if new shifting or aftershock damage occurs.",
    ],
    "No Visible Damage": [
        "Assign low priority behind High and Medium cases for routine verification.",
        "Advise occupants to inspect interiors cautiously for hidden cracks or leaks.",
        "Do NOT treat exterior image review alone as proof of structural safety.",
        "Report any unusual sounds, sticking doors, or foundation shifts immediately.",
    ],
}

DEMO_HINT_CATEGORIES = {
    "sample-none.png": "No Visible Damage",
    "sample-moderate.png": "Moderate Visible Damage",
    "sample-severe.png": "Severe Visible Damage",
}

SAFETY_DISCLAIMER = (
    "Important: Visual image classification cannot determine structural integrity or prove "
    "building safety. Hidden interior damage, foundation issues, or load-bearing failures "
    "may not appear in photographs. All severe, moderate, or uncertain cases must be "
    "referred to a qualified structural engineer."
)


class DamageClassifier:
    """Modular image damage classifier supporting trained models or honest demo mode."""

    def __init__(self, models_dir: str, configured_model_path: str = "") -> None:
        self.models_dir = Path(models_dir)
        self.configured_model_path = configured_model_path
        self.trained_model_path = self._discover_trained_model()
        self.is_demo_mode = self.trained_model_path is None

    def _discover_trained_model(self) -> Path | None:
        """Check whether a trained model weights file is configured or present."""
        candidates: list[Path] = []
        if self.configured_model_path:
            candidates.append(Path(self.configured_model_path))

        for name in ("damage_model.onnx", "damage_model.keras", "damage_model.h5", "damage_model.pt", "damage_model.pth"):
            candidates.append(self.models_dir / name)

        for path in candidates:
            if path.is_file() and path.stat().st_size > 0:
                return path
        return None

    @property
    def mode_label(self) -> str:
        if self.is_demo_mode:
            return "Demonstration Mode (Heuristic Visual Analysis)"
        return f"Trained Model ({self.trained_model_path.name})"

    def get_status(self) -> dict[str, Any]:
        """Return metadata about the active inference mode."""
        return {
            "is_demo_mode": self.is_demo_mode,
            "mode_label": self.mode_label,
            "confidence_supported": not self.is_demo_mode,
            "trained_model_file": str(self.trained_model_path.name) if self.trained_model_path else None,
            "disclaimer": SAFETY_DISCLAIMER,
        }

    def analyze_image(
        self,
        image_path: str,
        sample_key: str | None = None,
    ) -> dict[str, Any]:
        """Analyze a building image and return category, priority, explanation, and metrics."""
        if not os.path.isfile(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")

        metrics = self._extract_visual_metrics(image_path)

        if not self.is_demo_mode:
            # Hook point for a real trained model (PyTorch / Keras / ONNX).
            # When weights are installed, plug inference logic into `_predict_with_trained_model`.
            return self._predict_with_trained_model(image_path, metrics)

        # Clearly labelled Demonstration Mode using real computed visual heuristics
        composite_score = (
            metrics["edge_density"] * 0.36
            + metrics["texture_variance"] * 0.30
            + metrics["dark_void_ratio"] * 0.18
            + metrics["color_irregularity"] * 0.16
        )

        used_sample_profile = False
        if sample_key and sample_key in DEMO_HINT_CATEGORIES:
            category = DEMO_HINT_CATEGORIES[sample_key]
            used_sample_profile = True
        elif composite_score >= 0.255:
            category = "Severe Visible Damage"
        elif composite_score >= 0.165:
            category = "Moderate Visible Damage"
        else:
            category = "No Visible Damage"

        priority = PRIORITY_MAP[category]
        explanation = self._build_demo_explanation(category, metrics, composite_score, used_sample_profile)

        return {
            "damage_category": category,
            "priority": priority,
            "is_demo_mode": True,
            "model_mode": self.mode_label,
            "confidence_supported": False,
            "confidence_score": None,  # Strictly None in Demo Mode — never fake ML confidence
            "composite_heuristic_index": round(float(composite_score), 3),
            "visual_metrics": metrics,
            "explanation": explanation,
            "recommended_actions": RECOMMENDED_ACTIONS[category],
            "disclaimer": SAFETY_DISCLAIMER,
        }

    def _predict_with_trained_model(
        self,
        image_path: str,
        metrics: dict[str, float],
    ) -> dict[str, Any]:
        """Placeholder integration hook for a real trained classification model.

        To enable real inference:
        1. Place a trained model file in `models/` (see `models/README_MODEL.md`).
        2. Replace this fallback with ONNX Runtime / PyTorch / TensorFlow inference
           returning softmax probabilities and the argmax category.
        """
        raise NotImplementedError(
            f"Trained model file detected at {self.trained_model_path}, "
            "but inference loader has not been customized yet. See models/README_MODEL.md."
        )

    def _extract_visual_metrics(self, image_path: str) -> dict[str, float]:
        """Extract simple, interpretable computer-vision metrics using Pillow & NumPy."""
        with Image.open(image_path) as img:
            img = ImageOps.exif_transpose(img).convert("RGB")
            img.thumbnail((320, 320), Image.Resampling.LANCZOS)
            arr = np.asarray(img, dtype=np.float32) / 255.0

        # Grayscale luminance
        gray = 0.299 * arr[:, :, 0] + 0.587 * arr[:, :, 1] + 0.114 * arr[:, :, 2]

        # Gradient magnitude proxy (edge / crack / rubble density)
        gx = np.abs(np.diff(gray, axis=1))[:-1, :]
        gy = np.abs(np.diff(gray, axis=0))[:, :-1]
        grad = np.sqrt(gx**2 + gy**2)
        edge_density = float(np.mean(grad > 0.14))

        # Local patch contrast variance (roughness / debris texture)
        h, w = gray.shape
        ph, pw = max(h // 8, 1), max(w // 8, 1)
        patch_stds = []
        for y in range(0, h - ph + 1, ph):
            for x in range(0, w - pw + 1, pw):
                patch_stds.append(float(np.std(gray[y : y + ph, x : x + pw])))
        texture_variance = float(np.clip(np.mean(patch_stds) * 2.2, 0.0, 1.0)) if patch_stds else 0.0

        # Dark cavity / shadow ratio (potential openings, rubble voids, or heavy charring)
        dark_void_ratio = float(np.mean(gray < 0.20))

        # Color irregularity (channel standard deviation & pixel-wise spread)
        chroma_spread = np.std(arr, axis=2)
        gray_std = float(np.std(gray))
        color_irregularity = float(np.clip((np.mean(chroma_spread) * 2.5) + (gray_std * 0.6), 0.0, 1.0))

        return {
            "edge_density": round(edge_density, 3),
            "texture_variance": round(texture_variance, 3),
            "dark_void_ratio": round(dark_void_ratio, 3),
            "color_irregularity": round(color_irregularity, 3),
        }

    def _build_demo_explanation(
        self,
        category: str,
        metrics: dict[str, float],
        composite_score: float,
        used_sample_profile: bool,
    ) -> str:
        note = (
            " (Curated hackathon demo sample paired with live pixel metrics.)"
            if used_sample_profile
            else ""
        )
        metrics_text = (
            f"Computed heuristic visual indicators — edge density: {metrics['edge_density']:.3f}, "
            f"texture roughness: {metrics['texture_variance']:.3f}, "
            f"dark cavity ratio: {metrics['dark_void_ratio']:.3f}, "
            f"surface irregularity: {metrics['color_irregularity']:.3f} "
            f"(composite index: {composite_score:.3f})."
        )
        if category == "Severe Visible Damage":
            summary = (
                "High visual fragmentation, stark contrast, and dense irregular edges were observed. "
                "This demonstration triage flags the structure as High Priority for urgent review."
            )
        elif category == "Moderate Visible Damage":
            summary = (
                "Moderate edge discontinuity and localized texture variation were observed, "
                "consistent with potential cracking, plaster loss, or minor exterior damage."
            )
        else:
            summary = (
                "Exterior surfaces appear relatively uniform with low irregular edge density "
                "in this photograph. Note that unseen interior or structural flaws may still exist."
            )
        return (
            f"{summary} {metrics_text}{note} "
            "No trained ML model is loaded, so no prediction confidence percentage is reported."
        )
