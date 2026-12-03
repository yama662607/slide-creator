const pages = Array.from(document.querySelectorAll(".page"));
const detail = document.getElementById("detail");
const detailPreview = document.getElementById("detail-preview");
const checksDialog = document.getElementById("checks-dialog");
const checksList = document.getElementById("checks-list");
let current = 0;
function openChecks() {
  if (!checksDialog || !checksList) return;
  checksList.innerHTML = "";
  let prevIntensity = "";
  pages.forEach((page, index) => {
    const slide = page.querySelector(".slide");
    const title = (slide.querySelector(".heading")?.textContent || "(no title)").trim();
    const intensity = slide.dataset.intensity || "medium";
    const li = document.createElement("li");
    const warn = intensity === "strong" && prevIntensity === "strong" ? " [連続strong注意]" : "";
    li.innerHTML = `<span class="badge badge-${intensity}">${intensity}</span> <span class="chk-title"></span><span class="chk-warn">${warn}</span>`;
    li.querySelector(".chk-title").textContent = title;
    li.onclick = () => { checksDialog.close(); showSlide(index); };
    checksList.appendChild(li);
    prevIntensity = intensity;
  });
  if (!checksDialog.open) checksDialog.showModal();
}
document.getElementById("open-checks")?.addEventListener("click", openChecks);
document.getElementById("close-checks")?.addEventListener("click", () => checksDialog?.close());
checksDialog?.addEventListener("click", event => {
  if (event.target === checksDialog) checksDialog.close();
});
function fit(preview) {
  const slide = preview.querySelector(".slide");
  if (slide) slide.style.transform = "scale(" + preview.clientWidth / slide.offsetWidth + ")";
}
const observer = new ResizeObserver(entries => entries.forEach(entry => fit(entry.target)));
document.querySelectorAll(".preview").forEach(preview => observer.observe(preview));
function showSlide(index) {
  current = Math.max(0, Math.min(index, pages.length - 1));
  detailPreview.replaceChildren(pages[current].querySelector(".slide").cloneNode(true));
  document.getElementById("previous").disabled = current === 0;
  document.getElementById("next").disabled = current === pages.length - 1;
  if (!detail.open) detail.showModal();
  fit(detailPreview);
}
pages.forEach((page, index) => page.addEventListener("click", () => showSlide(index)));
document.getElementById("previous").onclick = () => showSlide(current - 1);
document.getElementById("next").onclick = () => showSlide(current + 1);
document.getElementById("close-detail").onclick = () => detail.close();
// A click anywhere except the slide and the buttons returns to the grid.
detail.addEventListener("click", event => {
  if (!event.target.closest(".preview, button")) detail.close();
});
document.addEventListener("keydown", event => {
  if (event.key === "c" && !detail.open && !event.metaKey && !event.ctrlKey) {
    if (checksDialog?.open) checksDialog.close();
    else openChecks();
    return;
  }
  if (!detail.open) return;
  if (event.key === "ArrowRight") showSlide(current + 1);
  if (event.key === "ArrowLeft") showSlide(current - 1);
});
window.mockReady = (async () => {
  await document.fonts.ready;
  await Promise.all(Array.from(document.images).map(img => img.decode().catch(() => {})));
  document.querySelectorAll(".preview").forEach(fit);
  return true;
})();
