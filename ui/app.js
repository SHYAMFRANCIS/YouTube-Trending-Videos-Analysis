const frame = document.getElementById("dashboardFrame");
const reloadBtn = document.getElementById("reloadBtn");

reloadBtn?.addEventListener("click", () => {
  if (!frame) return;
  frame.src = frame.src;
});

const fmt = new Intl.NumberFormat("en-US");

function updateFromQuery() {
  const params = new URLSearchParams(window.location.search);

  const videos = params.get("videos");
  const views = params.get("views");
  const likes = params.get("likes");
  const engagement = params.get("engagement");

  if (videos) document.getElementById("kpiVideos").textContent = fmt.format(Number(videos));
  if (views) document.getElementById("kpiViews").textContent = fmt.format(Number(views));
  if (likes) document.getElementById("kpiLikes").textContent = fmt.format(Number(likes));
  if (engagement) document.getElementById("kpiEngagement").textContent = Number(engagement).toFixed(4);
}

updateFromQuery();
