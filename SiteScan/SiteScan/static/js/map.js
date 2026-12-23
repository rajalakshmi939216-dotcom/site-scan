/* Interactive Leaflet Damage Map — Color-coded severity pins & fictional demo locations */

(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", () => {
    const mapEl = document.getElementById("damageMap");
    if (!mapEl || typeof L === "undefined") return;

    const defaultLat = Number(mapEl.dataset.lat || 13.0604);
    const defaultLng = Number(mapEl.dataset.lng || 80.2496);
    const defaultZoom = Number(mapEl.dataset.zoom || 13);

    const map = L.map("damageMap").setView([defaultLat, defaultLng], defaultZoom);

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors | Fictional demo pins by SiteScan",
      maxZoom: 19,
    }).addTo(map);

    const markersLayer = L.layerGroup().addTo(map);
    const markerById = new Map();
    let allMappedBuildings = [];
    let currentFilter = "ALL";

    const listContainer = document.getElementById("mapBuildingList");
    const countLabel = document.getElementById("mappedCountLabel");
    const fitBoundsBtn = document.getElementById("fitBoundsBtn");
    const filterButtons = document.querySelectorAll("#mapFilterPills .pill-btn");

    function createPinIcon(priority) {
      const cls =
        priority === "High"
          ? "ss-marker-high"
          : priority === "Medium"
          ? "ss-marker-medium"
          : "ss-marker-low";
      const glyph = priority === "High" ? "!" : priority === "Medium" ? "•" : "✓";
      return L.divIcon({
        className: "",
        html: `<div class="ss-marker ${cls}">${glyph}</div>`,
        iconSize: [28, 28],
        iconAnchor: [14, 14],
        popupAnchor: [0, -14],
      });
    }

    function fitAllVisible(items) {
      if (!items.length) return;
      const bounds = L.latLngBounds(items.map((b) => [b.latitude, b.longitude]));
      map.fitBounds(bounds.pad(0.18), { maxZoom: 15 });
    }

    function renderMapAndList() {
      markersLayer.clearLayers();
      markerById.clear();

      const filtered = allMappedBuildings.filter(
        (b) => currentFilter === "ALL" || b.priority === currentFilter
      );

      countLabel.textContent = `${filtered.length} location${filtered.length === 1 ? "" : "s"} plotted`;

      if (!filtered.length) {
        listContainer.innerHTML = `<p class="muted" style="font-size:0.84rem;padding:12px;">No mapped buildings match this severity filter.</p>`;
        return;
      }

      filtered.forEach((b) => {
        const marker = L.marker([b.latitude, b.longitude], {
          icon: createPinIcon(b.priority),
        });

        const popupHtml = `
          <div class="map-popup">
            <img src="${SiteScan.escapeHtml(b.image_url)}" alt="${SiteScan.escapeHtml(b.building_name)}" />
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:4px;">
              <span class="code-pill">${SiteScan.escapeHtml(b.building_code)}</span>
              ${SiteScan.priorityBadge(b.priority)}
            </div>
            <h4>${SiteScan.escapeHtml(b.building_name)}</h4>
            <p>${SiteScan.escapeHtml(b.location_label)}</p>
            <p><strong>${SiteScan.escapeHtml(b.damage_category)}</strong> &bull; ${SiteScan.escapeHtml(b.disaster_type)}</p>
            <button type="button" class="btn btn-primary btn-xs" style="width:100%;" onclick="window.SiteScan.openReportModal(${b.id})">
              View Full Report
            </button>
          </div>
        `;

        marker.bindPopup(popupHtml, {
          maxWidth: 245,
          autoPan: true,
          autoPanPaddingTopLeft: [24, 24],
          autoPanPaddingBottomRight: [24, 24],
        });
        marker.addTo(markersLayer);
        markerById.set(b.id, marker);
      });

      listContainer.innerHTML = filtered
        .map(
          (b) => `
          <button type="button" class="map-list-item" data-fly-id="${b.id}">
            <div class="map-list-item-top">
              <span class="code-pill">${SiteScan.escapeHtml(b.building_code)}</span>
              ${SiteScan.priorityBadge(b.priority)}
            </div>
            <h4>${SiteScan.escapeHtml(b.building_name)}</h4>
            <p>${SiteScan.escapeHtml(b.location_label)}</p>
          </button>`
        )
        .join("");

      listContainer.querySelectorAll("[data-fly-id]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const id = Number(btn.dataset.flyId);
          const target = markerById.get(id);
          if (target) {
            const topbar = document.querySelector(".topbar");
            const offset = (topbar ? topbar.getBoundingClientRect().height : 80) + 18;
            const rect = mapEl.getBoundingClientRect();
            if (rect.top < offset || rect.bottom > window.innerHeight) {
              window.scrollTo({
                top: window.scrollY + rect.top - offset,
                behavior: "smooth",
              });
            }
            const zoom = Math.max(map.getZoom(), 14);
            const markerPt = map.project(target.getLatLng(), zoom);
            const shiftedCenter = map.unproject([markerPt.x, markerPt.y - 105], zoom);
            map.setView(shiftedCenter, zoom, { animate: true, duration: 0.45 });
            setTimeout(() => target.openPopup(), 260);
          }
        });
      });

      fitAllVisible(filtered);
    }

    filterButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        currentFilter = btn.dataset.priority;
        filterButtons.forEach((b) => b.classList.toggle("active", b === btn));
        renderMapAndList();
      });
    });

    fitBoundsBtn.addEventListener("click", () => {
      const filtered = allMappedBuildings.filter(
        (b) => currentFilter === "ALL" || b.priority === currentFilter
      );
      fitAllVisible(filtered);
    });

    async function loadMappedBuildings() {
      try {
        const res = await fetch("/api/buildings?sort=priority");
        const data = await res.json();
        if (!res.ok) throw new Error(data.error || "Could not load building locations.");

        allMappedBuildings = (data.buildings || []).filter(
          (b) => b.latitude !== null && b.longitude !== null
        );
        renderMapAndList();
      } catch (err) {
        SiteScan.showToast(err.message, "error");
      }
    }

    loadMappedBuildings();
  });
})();
