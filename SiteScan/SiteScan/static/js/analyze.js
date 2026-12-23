/* AI Image Analysis — Drag & drop upload, preview, sample selection & API submission */

(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("analyzeForm");
    if (!form) return;

    const dropzone = document.getElementById("dropzone");
    const imageInput = document.getElementById("imageInput");
    const dropzoneEmpty = document.getElementById("dropzoneEmpty");
    const dropzonePreview = document.getElementById("dropzonePreview");
    const previewImg = document.getElementById("previewImg");
    const previewFilename = document.getElementById("previewFilename");
    const clearImageBtn = document.getElementById("clearImageBtn");
    const sampleImageInput = document.getElementById("sampleImageInput");
    const sampleTiles = document.querySelectorAll(".sample-tile");
    const buildingNameInput = document.getElementById("buildingName");
    const locationLabelInput = document.getElementById("locationLabel");
    const latInput = document.getElementById("latitude");
    const lngInput = document.getElementById("longitude");
    const fillDemoCoordsBtn = document.getElementById("fillDemoCoordsBtn");
    const submitBtn = document.getElementById("analyzeSubmitBtn");

    const resultPlaceholder = document.getElementById("resultPlaceholder");
    const resultLoading = document.getElementById("resultLoading");
    const resultContent = document.getElementById("resultContent");

    let selectedFile = null;

    function showPreview(src, label) {
      previewImg.src = src;
      previewFilename.textContent = label;
      dropzoneEmpty.hidden = true;
      dropzonePreview.hidden = false;
    }

    function clearSelection() {
      selectedFile = null;
      imageInput.value = "";
      sampleImageInput.value = "";
      sampleTiles.forEach((t) => t.classList.remove("selected"));
      previewImg.src = "";
      dropzonePreview.hidden = true;
      dropzoneEmpty.hidden = false;
    }

    function handleFile(file) {
      if (!file) return;
      const allowed = ["image/png", "image/jpeg", "image/webp"];
      if (!allowed.includes(file.type)) {
        SiteScan.showToast("Please choose a PNG, JPG, JPEG, or WEBP image.", "error");
        return;
      }
      if (file.size > 8 * 1024 * 1024) {
        SiteScan.showToast("File is larger than the 8 MB upload limit.", "error");
        return;
      }
      sampleImageInput.value = "";
      sampleTiles.forEach((t) => t.classList.remove("selected"));
      selectedFile = file;

      const reader = new FileReader();
      reader.onload = (e) => showPreview(e.target.result, `${file.name} (${(file.size / 1024).toFixed(0)} KB)`);
      reader.readAsDataURL(file);
    }

    dropzone.addEventListener("click", (e) => {
      if (e.target.closest("#clearImageBtn")) return;
      imageInput.click();
    });
    dropzone.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        imageInput.click();
      }
    });
    imageInput.addEventListener("change", () => {
      if (imageInput.files && imageInput.files[0]) handleFile(imageInput.files[0]);
    });

    ["dragenter", "dragover"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.add("dragover");
      });
    });
    ["dragleave", "drop"].forEach((evt) => {
      dropzone.addEventListener(evt, (e) => {
        e.preventDefault();
        dropzone.classList.remove("dragover");
      });
    });
    dropzone.addEventListener("drop", (e) => {
      const file = e.dataTransfer?.files?.[0];
      if (file) handleFile(file);
    });

    clearImageBtn.addEventListener("click", (e) => {
      e.stopPropagation();
      clearSelection();
    });

    // Quick sample tile selection
    sampleTiles.forEach((tile) => {
      tile.addEventListener("click", () => {
        const sampleFile = tile.dataset.sample;
        const sampleLabel = tile.dataset.label;
        selectedFile = null;
        imageInput.value = "";
        sampleImageInput.value = sampleFile;
        sampleTiles.forEach((t) => t.classList.toggle("selected", t === tile));
        showPreview(`/static/images/${sampleFile}`, `Demo Sample: ${sampleFile}`);
        if (!buildingNameInput.value.trim()) {
          buildingNameInput.value = sampleLabel;
        }
        if (!locationLabelInput.value.trim()) {
          locationLabelInput.value = "Harborview Demo Zone (Fictional Sample)";
        }
      });
    });

    // Random fictional coordinate near default map center
    fillDemoCoordsBtn.addEventListener("click", () => {
      const lat = 13.045 + Math.random() * 0.032;
      const lng = 80.235 + Math.random() * 0.036;
      latInput.value = lat.toFixed(4);
      lngInput.value = lng.toFixed(4);
      if (!locationLabelInput.value.trim()) {
        locationLabelInput.value = "Fictional Harborview Grid Sector";
      }
      SiteScan.showToast("Filled fictional coordinates near Harborview Demo Map.", "info");
    });

    function renderResult(report, analysis) {
      const sevClass = SiteScan.severityClass(report.priority);
      const confidenceHtml = analysis.confidence_supported && analysis.confidence_score !== null
        ? `<strong>${Number(analysis.confidence_score).toFixed(1)}%</strong>`
        : `<strong>Not available (Demo Mode)</strong>`;

      const modeBadge = analysis.is_demo_mode
        ? `<span class="badge badge-demo"><i class="fa-solid fa-flask"></i> Demonstration Mode</span>`
        : `<span class="badge badge-low"><i class="fa-solid fa-microchip"></i> Trained Model</span>`;

      const actionsHtml = (report.recommended_actions || [])
        .map((a) => `<li>${SiteScan.escapeHtml(a)}</li>`)
        .join("");

      resultContent.innerHTML = `
        <div class="result-banner ${sevClass}">
          <div class="result-banner-top">
            ${SiteScan.priorityBadge(report.priority)}
            ${modeBadge}
          </div>
          <h3>${SiteScan.escapeHtml(report.damage_category)}</h3>
          <p class="result-explanation" style="margin-top:6px;">
            Saved as <strong>${SiteScan.escapeHtml(report.building_code)}</strong> — ${SiteScan.escapeHtml(report.building_name)}
          </p>
        </div>

        <div class="result-meta-grid">
          <div class="meta-box"><span>Building ID</span><strong>${SiteScan.escapeHtml(report.building_code)}</strong></div>
          <div class="meta-box"><span>Prediction Confidence</span>${confidenceHtml}</div>
          <div class="meta-box"><span>Disaster Event</span><strong>${SiteScan.escapeHtml(report.disaster_type)}</strong></div>
          <div class="meta-box"><span>Timestamp</span><strong>${SiteScan.escapeHtml(SiteScan.formatDate(report.created_at))}</strong></div>
        </div>

        <h4 class="result-section-title">Assessment Explanation</h4>
        <p class="result-explanation">${SiteScan.escapeHtml(analysis.explanation)}</p>

        <h4 class="result-section-title">Computed Visual Feature Indicators</h4>
        <div class="metrics-bars">${SiteScan.renderMetricsBars(analysis.visual_metrics)}</div>

        <h4 class="result-section-title">Recommended Next Steps for Inspection</h4>
        <ul class="actions-list">${actionsHtml}</ul>

        <div class="disclaimer-box">
          <i class="fa-solid fa-triangle-exclamation"></i>
          <span>${SiteScan.escapeHtml(analysis.disclaimer)}</span>
        </div>

        <div class="result-footer-actions">
          <a href="/reports" class="btn btn-primary btn-sm"><i class="fa-solid fa-file-shield"></i> View All Reports</a>
          <a href="/map" class="btn btn-outline btn-sm"><i class="fa-solid fa-map-location-dot"></i> Open Damage Map</a>
          <button type="button" class="btn btn-outline btn-sm" id="viewSavedModalBtn"><i class="fa-solid fa-eye"></i> Inspect Saved Record</button>
        </div>
      `;

      resultContent.querySelector("#viewSavedModalBtn").addEventListener("click", () => {
        SiteScan.openReportModal(report.id);
      });
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      if (!selectedFile && !sampleImageInput.value) {
        SiteScan.showToast("Please upload a building photo or select a demo sample.", "error");
        return;
      }

      const fd = new FormData();
      if (selectedFile) {
        fd.append("image", selectedFile);
      } else {
        fd.append("sample_image", sampleImageInput.value);
      }
      fd.append("building_name", buildingNameInput.value.trim());
      fd.append("disaster_type", document.getElementById("disasterType").value);
      fd.append("location_label", locationLabelInput.value.trim());
      fd.append("latitude", latInput.value.trim());
      fd.append("longitude", lngInput.value.trim());
      fd.append("inspector_notes", document.getElementById("inspectorNotes").value.trim());

      submitBtn.disabled = true;
      resultPlaceholder.hidden = true;
      resultContent.hidden = true;
      resultLoading.hidden = false;

      try {
        const res = await fetch("/api/analyze", { method: "POST", body: fd });
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Analysis failed.");

        renderResult(data.report, data.analysis);
        resultLoading.hidden = true;
        resultContent.hidden = false;
        SiteScan.showToast(`Report ${data.report.building_code} saved to SQLite.`, "success");
      } catch (err) {
        resultLoading.hidden = true;
        resultPlaceholder.hidden = false;
        SiteScan.showToast(err.message, "error");
      } finally {
        submitBtn.disabled = false;
      }
    });
  });
})();
