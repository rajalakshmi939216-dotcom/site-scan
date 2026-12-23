/* Building Reports — Search, filtering, priority sorting, modal inspection & deletion */

(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", () => {
    const tbody = document.getElementById("reportsTableBody");
    if (!tbody) return;

    const searchInput = document.getElementById("reportSearch");
    const prioritySelect = document.getElementById("filterPriority");
    const disasterSelect = document.getElementById("filterDisaster");
    const sortSelect = document.getElementById("sortReports");
    const resetBtn = document.getElementById("resetFiltersBtn");
    const countLabel = document.getElementById("reportsCountLabel");

    let searchTimer = null;

    async function fetchReports() {
      const params = new URLSearchParams();
      if (searchInput.value.trim()) params.set("search", searchInput.value.trim());
      if (prioritySelect.value) params.set("priority", prioritySelect.value);
      if (disasterSelect.value) params.set("disaster_type", disasterSelect.value);
      if (sortSelect.value) params.set("sort", sortSelect.value);

      try {
        const res = await fetch(`/api/buildings?${params.toString()}`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Failed to load reports.");
        renderRows(data.buildings || []);
        countLabel.textContent = `Showing ${data.count} building report${data.count === 1 ? "" : "s"}`;
      } catch (err) {
        tbody.innerHTML = `<tr><td colspan="8" class="empty-cell">${SiteScan.escapeHtml(err.message)}</td></tr>`;
        SiteScan.showToast(err.message, "error");
      }
    }

    function renderRows(items) {
      if (!items.length) {
        tbody.innerHTML = `<tr><td colspan="8" class="empty-cell">No building reports match the selected filters.</td></tr>`;
        return;
      }

      tbody.innerHTML = items
        .map(
          (b) => `
          <tr>
            <td><span class="code-pill">${SiteScan.escapeHtml(b.building_code)}</span></td>
            <td>
              <img class="table-thumb" src="${SiteScan.escapeHtml(b.image_url)}" alt="${SiteScan.escapeHtml(b.building_name)}" loading="lazy" />
            </td>
            <td>
              <div class="cell-primary">
                ${SiteScan.escapeHtml(b.building_name)}
                ${b.is_sample ? `<span class="badge badge-sample">Sample</span>` : ""}
              </div>
              <div class="cell-sub">${SiteScan.escapeHtml(b.location_label)}</div>
            </td>
            <td>${SiteScan.escapeHtml(b.disaster_type)}</td>
            <td>${SiteScan.damageBadge(b.damage_category)}</td>
            <td>${SiteScan.priorityBadge(b.priority)}</td>
            <td class="muted" style="white-space:nowrap;">${SiteScan.escapeHtml(SiteScan.formatDate(b.created_at))}</td>
            <td>
              <div class="row-actions">
                <button type="button" class="btn btn-outline btn-xs" data-view-id="${b.id}" title="View report details">
                  <i class="fa-solid fa-eye"></i> View
                </button>
                <button type="button" class="btn btn-danger-outline btn-xs" data-delete-id="${b.id}" data-delete-code="${SiteScan.escapeHtml(b.building_code)}" title="Delete report">
                  <i class="fa-solid fa-trash-can"></i>
                </button>
              </div>
            </td>
          </tr>`
        )
        .join("");

      tbody.querySelectorAll("[data-view-id]").forEach((btn) => {
        btn.addEventListener("click", () => SiteScan.openReportModal(btn.dataset.viewId));
      });

      tbody.querySelectorAll("[data-delete-id]").forEach((btn) => {
        btn.addEventListener("click", async () => {
          const id = btn.dataset.deleteId;
          const code = btn.dataset.deleteCode;
          if (!confirm(`Delete building report ${code}? This action cannot be undone.`)) return;
          try {
            const res = await fetch(`/api/buildings/${encodeURIComponent(id)}`, { method: "DELETE" });
            const data = await res.json();
            if (!res.ok) throw new Error(data.error || "Could not delete report.");
            SiteScan.showToast(`Deleted report ${code}.`, "success");
            fetchReports();
          } catch (err) {
            SiteScan.showToast(err.message, "error");
          }
        });
      });
    }

    searchInput.addEventListener("input", () => {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(fetchReports, 220);
    });
    prioritySelect.addEventListener("change", fetchReports);
    disasterSelect.addEventListener("change", fetchReports);
    sortSelect.addEventListener("change", fetchReports);
    resetBtn.addEventListener("click", () => {
      searchInput.value = "";
      prioritySelect.value = "";
      disasterSelect.value = "";
      sortSelect.value = "priority";
      fetchReports();
    });

    fetchReports();
  });
})();
