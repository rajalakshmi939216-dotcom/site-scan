/* Shared SiteScan UI utilities, mobile navigation, modal & toast helpers */

(function () {
  "use strict";

  const SiteScan = {
    escapeHtml(value) {
      if (value === null || value === undefined) return "";
      return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
    },

    priorityBadge(priority) {
      const p = String(priority || "Low");
      if (p === "High") return `<span class="badge badge-high"><i class="fa-solid fa-circle-exclamation"></i> High Priority</span>`;
      if (p === "Medium") return `<span class="badge badge-medium"><i class="fa-solid fa-clock"></i> Medium Priority</span>`;
      return `<span class="badge badge-low"><i class="fa-solid fa-check"></i> Low Priority</span>`;
    },

    damageBadge(category) {
      const c = String(category || "");
      if (c === "Severe Visible Damage") return `<span class="badge badge-high">${SiteScan.escapeHtml(c)}</span>`;
      if (c === "Moderate Visible Damage") return `<span class="badge badge-medium">${SiteScan.escapeHtml(c)}</span>`;
      return `<span class="badge badge-low">${SiteScan.escapeHtml(c)}</span>`;
    },

    severityClass(priority) {
      if (priority === "High") return "sev-high";
      if (priority === "Medium") return "sev-medium";
      return "sev-low";
    },

    showToast(message, type = "info") {
      const container = document.getElementById("toastContainer");
      if (!container) return;
      const el = document.createElement("div");
      el.className = `toast toast-${type}`;
      const icon = type === "error" ? "fa-circle-xmark" : type === "success" ? "fa-circle-check" : "fa-circle-info";
      el.innerHTML = `<i class="fa-solid ${icon}"></i><span>${SiteScan.escapeHtml(message)}</span>`;
      container.appendChild(el);
      setTimeout(() => el.remove(), 4200);
    },

    formatDate(ts) {
      if (!ts) return "—";
      return String(ts).replace("T", " ").slice(0, 16);
    },

    renderMetricsBars(metrics) {
      if (!metrics || typeof metrics !== "object") return "";
      const labels = [
        ["edge_density", "Edge / Crack Density", 0.4],
        ["texture_variance", "Surface Roughness", 0.7],
        ["dark_void_ratio", "Dark Cavity Ratio", 0.4],
        ["color_irregularity", "Color Irregularity", 0.6],
      ];
      return labels
        .map(([key, label, scale]) => {
          const val = Number(metrics[key] ?? 0);
          const pct = Math.min(100, Math.round((val / scale) * 100));
          return `
            <div class="metric-bar-row">
              <span>${label}</span>
              <div class="metric-track"><div class="metric-fill" style="width:${pct}%"></div></div>
              <strong>${val.toFixed(3)}</strong>
            </div>`;
        })
        .join("");
    },

    async openReportModal(reportId) {
      const modal = document.getElementById("reportModal");
      const body = document.getElementById("modalBody");
      const codeEl = document.getElementById("modalBuildingCode");
      const titleEl = document.getElementById("modalTitle");
      if (!modal || !body) return;

      codeEl.textContent = "Loading…";
      titleEl.textContent = "Building Assessment Report";
      body.innerHTML = `<div class="result-loading"><div class="spinner"></div><p>Fetching report from SQLite…</p></div>`;
      modal.hidden = false;

      try {
        const res = await fetch(`/api/buildings/${encodeURIComponent(reportId)}`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Could not load report.");

        codeEl.textContent = data.building_code;
        titleEl.textContent = data.building_name;

        const actions = (data.recommended_actions || [])
          .map((a) => `<li>${SiteScan.escapeHtml(a)}</li>`)
          .join("");

        const coordsText =
          data.latitude !== null && data.longitude !== null
            ? `${Number(data.latitude).toFixed(4)}, ${Number(data.longitude).toFixed(4)}`
            : "Not provided";

        const confidenceBlock =
          data.confidence_score !== null && data.confidence_score !== undefined
            ? `<strong>${Number(data.confidence_score).toFixed(1)}%</strong>`
            : `<strong>N/A (Demo Mode)</strong>`;

        body.innerHTML = `
          <img class="modal-image" src="${SiteScan.escapeHtml(data.image_url)}" alt="${SiteScan.escapeHtml(data.building_name)}" />
          <div class="result-banner ${SiteScan.severityClass(data.priority)}">
            <div class="result-banner-top">
              ${SiteScan.damageBadge(data.damage_category)}
              ${SiteScan.priorityBadge(data.priority)}
            </div>
            <p class="result-explanation">${SiteScan.escapeHtml(data.explanation)}</p>
          </div>
          <div class="result-meta-grid">
            <div class="meta-box"><span>Location</span><strong>${SiteScan.escapeHtml(data.location_label)}</strong></div>
            <div class="meta-box"><span>Disaster Event</span><strong>${SiteScan.escapeHtml(data.disaster_type)}</strong></div>
            <div class="meta-box"><span>Assessed Date &amp; Time</span><strong>${SiteScan.escapeHtml(SiteScan.formatDate(data.created_at))}</strong></div>
            <div class="meta-box"><span>ML Confidence</span>${confidenceBlock}</div>
            <div class="meta-box"><span>Analysis Mode</span><strong>${SiteScan.escapeHtml(data.model_mode)}</strong></div>
            <div class="meta-box"><span>Map Coordinates</span><strong>${SiteScan.escapeHtml(coordsText)}</strong></div>
          </div>
          ${data.inspector_notes ? `<div class="meta-box" style="margin-bottom:12px;"><span>Field Notes</span><strong>${SiteScan.escapeHtml(data.inspector_notes)}</strong></div>` : ""}
          <h4 class="result-section-title">Heuristic Visual Feature Indicators</h4>
          <div class="metrics-bars">${SiteScan.renderMetricsBars(data.visual_metrics)}</div>
          <h4 class="result-section-title">Recommended Next Steps</h4>
          <ul class="actions-list">${actions}</ul>
          <div class="disclaimer-box">
            <i class="fa-solid fa-triangle-exclamation"></i>
            <span>Image classification does <strong>not</strong> confirm structural safety. Refer all severe, moderate, or uncertain cases to a licensed structural engineer.</span>
          </div>
        `;
      } catch (err) {
        body.innerHTML = `<div class="disclaimer-box" style="background:#fef2f2;border-color:#fecaca;color:#991b1b;">${SiteScan.escapeHtml(err.message)}</div>`;
      }
    },

    closeReportModal() {
      const modal = document.getElementById("reportModal");
      if (modal) modal.hidden = true;
    },
  };

  window.SiteScan = SiteScan;

  document.addEventListener("DOMContentLoaded", () => {
    // Mobile sidebar drawer
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebarOverlay");
    const openBtn = document.getElementById("menuToggle");
    const closeBtn = document.getElementById("sidebarClose");

    const toggleSidebar = (open) => {
      if (!sidebar || !overlay) return;
      sidebar.classList.toggle("open", open);
      overlay.classList.toggle("open", open);
    };
    if (openBtn) openBtn.addEventListener("click", () => toggleSidebar(true));
    if (closeBtn) closeBtn.addEventListener("click", () => toggleSidebar(false));
    if (overlay) overlay.addEventListener("click", () => toggleSidebar(false));

    // Modal close events
    const modal = document.getElementById("reportModal");
    const modalClose = document.getElementById("modalClose");
    if (modalClose) modalClose.addEventListener("click", SiteScan.closeReportModal);
    if (modal) {
      modal.addEventListener("click", (e) => {
        if (e.target === modal) SiteScan.closeReportModal();
      });
    }
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") SiteScan.closeReportModal();
    });
  });
})();
