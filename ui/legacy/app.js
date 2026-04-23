const frame = document.getElementById("dashboardFrame");
const reloadBtn = document.getElementById("reloadBtn");
const previewStatus = document.getElementById("previewStatus");
const previewHint = document.getElementById("previewHint");
let loadTimeoutId = null;

function setStatus(message) {
  if (!previewStatus) return;
  previewStatus.textContent = message;
}

function showHint(message) {
  if (!previewHint) return;
  previewHint.textContent = message;
  previewHint.hidden = false;
}

function hideHint() {
  if (!previewHint) return;
  previewHint.hidden = true;
}

function clearLoadGuard() {
  if (loadTimeoutId === null) return;
  window.clearTimeout(loadTimeoutId);
  loadTimeoutId = null;
}

function startLoadGuard() {
  if (!frame) return;
  clearLoadGuard();
  setStatus("Loading...");
  loadTimeoutId = window.setTimeout(() => {
    setStatus("Unavailable");
    showHint("Preview unavailable. Generate data/output/dashboard.html and reload.");
  }, 6000);
}

function reloadFrame() {
  if (!frame) return;

  const baseUrl = frame.getAttribute("src") || frame.src;
  const url = new URL(baseUrl, window.location.href);
  url.searchParams.set("_ts", String(Date.now()));
  frame.src = url.toString();
  setStatus("Refreshing...");
  hideHint();
  startLoadGuard();
}

reloadBtn?.addEventListener("click", () => {
  reloadFrame();
});

frame?.addEventListener("load", () => {
  clearLoadGuard();
  setStatus("Loaded");
  hideHint();
});

frame?.addEventListener("error", () => {
  clearLoadGuard();
  setStatus("Unavailable");
  showHint("Preview unavailable. Generate data/output/dashboard.html and reload.");
});

const fmt = new Intl.NumberFormat("en-US");

function toFiniteNumber(value) {
  const number = Number(value);
  return Number.isFinite(number) ? number : null;
}

function updateFromQuery() {
  const params = new URLSearchParams(window.location.search);

  const videos = toFiniteNumber(params.get("videos"));
  const views = toFiniteNumber(params.get("views"));
  const likes = toFiniteNumber(params.get("likes"));
  const engagement = toFiniteNumber(params.get("engagement"));

  if (videos !== null) document.getElementById("kpiVideos").textContent = fmt.format(videos);
  if (views !== null) document.getElementById("kpiViews").textContent = fmt.format(views);
  if (likes !== null) document.getElementById("kpiLikes").textContent = fmt.format(likes);
  if (engagement !== null) document.getElementById("kpiEngagement").textContent = engagement.toFixed(4);
}

updateFromQuery();
startLoadGuard();
