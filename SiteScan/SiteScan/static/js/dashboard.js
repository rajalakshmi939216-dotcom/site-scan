/* Admin Dashboard — KPI loading, Chart.js visualizations & priority queue */

(function () {
  "use strict";

  const chartInstances = {};

  function destroyChart(key) {
    if (chartInstances[key]) {
      chartInstances[key].destroy();
      delete chartInstances[key];
    }
  }

  function renderCharts(stats) {
    if (typeof Chart === "undefined") return;

    Chart.defaults.font.family = "Inter, -apple-system, BlinkMacSystemFont, sans-serif";
    Chart.defaults.color = "#475569";

    // 1. Damage Category Distribution Doughnut
    destroyChart("damage");
    const damageCtx = document.getElementById("damageChart");
    if (damageCtx) {
      chartInstances.damage = new Chart(damageCtx, {
        type: "doughnut",
        data: {
          labels: ["No Visible Damage", "Moderate Visible Damage", "Severe Visible Damage"],
          datasets: [
            {
              data: [
                stats.damage_distribution["No Visible Damage"] || 0,
                stats.damage_distribution["Moderate Visible Damage"] || 0,
                stats.damage_distribution["Severe Visible Damage"] || 0,
              ],
              backgroundColor: ["#10b981", "#f59e0b", "#dc2626"],
              borderWidth: 2,
              borderColor: "#ffffff",
              hoverOffset: 6,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          cutout: "62%",
          plugins: {
            legend: { position: "bottom", labels: { boxWidth: 12, padding: 14 } },
          },
        },
      });
    }

    // 2. Priority Breakdown Bar Chart
    destroyChart("priority");
    const priorityCtx = document.getElementById("priorityChart");
    if (priorityCtx) {
      chartInstances.priority = new Chart(priorityCtx, {
        type: "bar",
        data: {
          labels: ["High Priority", "Medium Priority", "Low Priority"],
          datasets: [
            {
              label: "Buildings",
              data: [
                stats.priority_distribution.High || 0,
                stats.priority_distribution.Medium || 0,
                stats.priority_distribution.Low || 0,
              ],
              backgroundColor: ["#dc2626", "#f59e0b", "#059669"],
              borderRadius: 8,
              maxBarThickness: 58,
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            y: { beginAtZero: true, ticks: { precision: 0 }, grid: { color: "#e2e8f0" } },
            x: { grid: { display: false } },
          },
        },
      });
    }

    // 3. Disaster Type Bar Chart
    destroyChart("disaster");
    const disasterCtx = document.getElementById("disasterChart");
    if (disasterCtx) {
      const labels = Object.keys(stats.disaster_distribution || {});
      const values = Object.values(stats.disaster_distribution || {});
      chartInstances.disaster = new Chart(disasterCtx, {
        type: "bar",
        data: {
          labels,
          datasets: [
            {
              label: "Reported Buildings",
              data: values,
              backgroundColor: ["#0f2448", "#2563eb", "#0ea5e9", "#6366f1", "#475569"],
              borderRadius: 8,
              maxBarThickness: 48,
            },
          ],
        },
        options: {
          indexAxis: "y",
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            x: { beginAtZero: true, ticks: { precision: 0 }, grid: { color: "#e2e8f0" } },
            y: { grid: { display: false } },
          },
        },
      });
    }

    // 4. Assessment Timeline Line Chart
    destroyChart("timeline");
    const timelineCtx = document.getElementById("timelineChart");
    if (timelineCtx) {
      chartInstances.timeline = new Chart(timelineCtx, {
        type: "line",
        data: {
          labels: stats.timeline?.labels || [],
          datasets: [
            {
              label: "Assessments Logged",
              data: stats.timeline?.counts || [],
              borderColor: "#2563eb",
              backgroundColor: "rgba(37, 99, 235, 0.14)",
              borderWidth: 2.5,
              tension: 0.35,
              fill: true,
              pointRadius: 4,
              pointBackgroundColor: "#0f2448",
            },
          ],
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: { legend: { display: false } },
          scales: {
            y: { beginAtZero: true, ticks: { precision: 0 }, grid: { color: "#e2e8f0" } },
            x: { grid: { display: false } },
          },
        },
      });
    }
  }

  function renderPriorityQueue(items) {
    const tbody = document.getElementById("priorityQueueBody");
    if (!tbody) return;

    if (!items || !items.length) {
      tbody.innerHTML = `<tr><td colspan="7" class="empty-cell">No building assessments logged yet. Upload an image to get started.</td></tr>`;
      return;
    }

    tbody.innerHTML = items
      .map(
        (b) => `
        <tr>
          <td><span class="code-pill">${SiteScan.escapeHtml(b.building_code)}</span></td>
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
          <td class="muted">${SiteScan.escapeHtml(SiteScan.formatDate(b.created_at))}</td>
          <td>
            <button class="btn btn-outline btn-xs" data-view-id="${b.id}">
              <i class="fa-solid fa-eye"></i> View
            </button>
          </td>
        </tr>`
      )
      .join("");

    tbody.querySelectorAll("[data-view-id]").forEach((btn) => {
      btn.addEventListener("click", () => SiteScan.openReportModal(btn.dataset.viewId));
    });
  }

  async function loadDashboard() {
    try {
      const res = await fetch("/api/stats");
      const stats = await res.json();
      if (!res.ok) throw new Error(stats.error || "Failed to load dashboard data.");

      document.getElementById("kpiTotalReported").textContent = stats.total_reported;
      document.getElementById("kpiTotalAssessed").textContent = stats.total_assessed;
      document.getElementById("kpiSevere").textContent = stats.severe_cases;
      document.getElementById("kpiModerate").textContent = stats.moderate_cases;
      document.getElementById("kpiLowPriority").textContent = stats.low_priority_cases;
      document.getElementById("kpiSampleMeta").textContent = `${stats.sample_records_count} fictional sample records`;

      renderCharts(stats);
      renderPriorityQueue(stats.priority_queue);
    } catch (err) {
      SiteScan.showToast(err.message, "error");
    }
  }

  document.addEventListener("DOMContentLoaded", loadDashboard);
})();
