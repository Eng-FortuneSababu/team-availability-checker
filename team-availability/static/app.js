const grid = document.getElementById("grid");
const summary = document.getElementById("summary");
const banner = document.getElementById("banner");

let members = [];
let bannerTimer = null;

function showError(message) {
  banner.textContent = message;
  banner.hidden = false;
  clearTimeout(bannerTimer);
  bannerTimer = setTimeout(() => (banner.hidden = true), 6000);
}

function updateSummary() {
  const available = members.filter((m) => m.available).length;
  summary.textContent = `${available} of ${members.length} members available`;
}

// Draws a card from confirmed server state only.
function paintCard(card, member) {
  card.classList.toggle("available", member.available);
  card.classList.toggle("unavailable", !member.available);
  card.querySelector("input").checked = member.available;
  card.querySelector(".status").textContent = member.available ? "Available" : "Not available";
}

function buildCard(member) {
  const card = document.createElement("article");
  card.className = "card";
  card.dataset.id = member.id;

  const info = document.createElement("div");
  info.className = "card-info";
  const name = document.createElement("h2");
  name.textContent = member.name;
  const role = document.createElement("p");
  role.className = "role";
  role.textContent = member.role;
  const status = document.createElement("p");
  status.className = "status";
  info.append(name, role, status);

  const label = document.createElement("label");
  label.className = "switch";
  const input = document.createElement("input");
  input.type = "checkbox";
  input.setAttribute("role", "switch");
  input.setAttribute("aria-label", `${member.name} is available`);
  input.addEventListener("change", () => saveAvailability(member.id, input));
  const track = document.createElement("span");
  track.className = "track";
  label.append(input, track);

  card.append(info, label);
  paintCard(card, member);
  return card;
}

async function saveAvailability(id, input) {
  const card = grid.querySelector(`[data-id="${id}"]`);
  const member = members.find((m) => m.id === id);
  const requested = input.checked;

  // The toggle shows the request; the card colour waits for the server.
  card.classList.add("pending");
  input.disabled = true;

  try {
    const res = await fetch(`/members/${id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ available: requested }),
    });
    const body = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(body.error || `server returned ${res.status}`);

    member.available = body.available; // confirmed by the server
    paintCard(card, member);
    updateSummary();
  } catch (err) {
    paintCard(card, member); // switch the toggle back to the last saved state
    showError(`Couldn't update ${member.name}: ${err.message}. Please try again.`);
  } finally {
    card.classList.remove("pending");
    input.disabled = false;
  }
}

async function loadMembers() {
  try {
    const res = await fetch("/members");
    if (!res.ok) throw new Error(`server returned ${res.status}`);
    members = await res.json();
    grid.replaceChildren(...members.map(buildCard));
    updateSummary();
  } catch (err) {
    summary.textContent = "Team unavailable";
    showError(`Couldn't load team members: ${err.message}.`);
  }
}

loadMembers();
