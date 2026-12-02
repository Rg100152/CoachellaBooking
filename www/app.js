// Plain vanilla JS (no framework). Talks to Flask JSON API.
// Works in browser AND inside Capacitor (same origin when served by Flask,
// or set apiBase when bundled remotely/offline).

const apiBase = window.COCACHELLA_API_BASE || ""; // e.g. http://10.0.2.2:5000

async function getJSON(path) {
  const res = await fetch(apiBase + path, { headers: { Accept: "application/json" } });
  if (!res.ok) throw new Error("HTTP " + res.status);
  return res.json();
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"]/g, c =>
    ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

function rupees(paise) {
  return "₹" + (paise / 100).toLocaleString("en-IN");
}

async function renderEvents() {
  const app = document.getElementById("app");
  try {
    const events = await getJSON("/api/events");
    if (!events.length) { app.innerHTML = '<p class="muted">No events.</p>'; return; }
    app.innerHTML = events.map(ev => `
      <article class="card" data-id="${ev.id}">
        <h2>${esc(ev.name)}</h2>
        <p class="muted">${esc(ev.venue)} · ${esc(ev.start_date)} → ${esc(ev.end_date)}</p>
        <p>${esc(ev.description || "")}</p>
        <button class="open" data-id="${ev.id}">View tickets</button>
      </article>`).join("");
    app.querySelectorAll(".open").forEach(b =>
      b.addEventListener("click", () => renderEvent(b.dataset.id)));
  } catch (e) {
    app.innerHTML = `<p class="muted">Error loading events: ${esc(e.message)}</p>`;
  }
}

async function renderEvent(id) {
  const app = document.getElementById("app");
  try {
    const { event, ticket_types } = await getJSON("/api/events/" + id);
    app.innerHTML = `
      <button class="back">← Events</button>
      <article class="card">
        <h2>${esc(event.name)}</h2>
        <p class="muted">${esc(event.venue)} · ${esc(event.start_date)} → ${esc(event.end_date)}</p>
        <p>${esc(event.description || "")}</p>
      </article>
      <section class="card">
        <h3>Tickets</h3>
        ${ticket_types.map(tt => `
          <div class="tt">
            <span>${esc(tt.name)} <span class="muted">(max ${tt.max_per_user})</span></span>
            <span class="price">${rupees(tt.price)} · ${tt.available} left</span>
          </div>`).join("")}
        <p class="muted small">Booking/payment — Step 4 pending.</p>
      </section>`;
    app.querySelector(".back").addEventListener("click", renderEvents);
  } catch (e) {
    app.innerHTML = `<p class="muted">Error: ${esc(e.message)}</p>`;
  }
}

document.addEventListener("DOMContentLoaded", renderEvents);
