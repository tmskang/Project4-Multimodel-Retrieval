const byId = (id) => document.getElementById(id);
const query = byId("query");
const file = byId("file");
const preview = byId("preview");
const cards = byId("cards");
const detail = byId("detail");
const addDialog = byId("add-dialog");
const addForm = byId("add-form");
const galleryPage = () => location.hash === "#gallery";
const number = (id) => String(id).padStart(2, "0");

let mode = "text";
let selectedFile = null;
let gallery = [];
let result = null;
let currentItem = null;
let pending = null;

async function request(url, options) {
  const response = await fetch(url, options);
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(typeof error.detail === "string" ? error.detail : "请求失败，请稍后重试。");
  }
  return response.json();
}

function notify(message = "", loading = false) {
  byId("notice").hidden = !message;
  byId("notice").textContent = message;
  byId("notice").classList.toggle("loading", loading);
}

function setBusy(active) {
  byId("submit").disabled = active;
  byId("submit").querySelector("span").textContent = active ? "检索中" : "检索";
  cards.setAttribute("aria-busy", String(active));
}

function cancelSearch() {
  if (pending) pending.abort();
  pending = null;
  setBusy(false);
  notify();
}

function showDetail(item) {
  currentItem = item;
  const score = item.score == null ? "" : " · 相似度 " + item.score.toFixed(3);
  byId("detail-name").textContent = "图片 " + number(item.id) + score;
  byId("detail-photo").src = item.image;
  byId("detail-photo").alt = item.caption;
  byId("headline").hidden = !item.headline;
  byId("headline").textContent = item.headline;
  byId("caption").textContent = item.caption;
  detail.showModal();
}

function makeCard(item, index, showScores) {
  const card = byId("card-template").content.firstElementChild.cloneNode(true);
  const image = card.querySelector("img");
  image.src = item.image;
  image.alt = "";
  if (index >= 6) image.loading = "lazy";
  const rank = card.querySelector(".rank");
  rank.hidden = !showScores;
  rank.textContent = "#" + (index + 1);
  const score = card.querySelector(".score");
  score.hidden = !showScores;
  if (showScores) {
    const value = document.createElement("b");
    value.textContent = item.score.toFixed(3);
    score.append("相似度", value);
  }
  const isCaption = showScores && mode === "image";
  card.querySelector("strong").textContent = (isCaption ? "配文 " : "图片 ") + number(item.id);
  card.querySelector(".caption").textContent = isCaption ? item.text : item.caption;
  card.addEventListener("click", () => {
    if (!galleryPage() && mode === "image" && !result) {
      searchFromGallery(item);
    } else {
      showDetail(item);
    }
  });
  return card;
}

function render() {
  const inGallery = galleryPage();
  const hasResult = !inGallery && result !== null;
  const items = hasResult ? result.matches : gallery;
  const limit = byId("limit").value;
  const count = hasResult && limit !== "all" ? Number(limit) : items.length;
  let title = "我的图库";
  if (!inGallery) {
    title = hasResult ? "检索结果" : mode === "image" ? "选择示例图片" : "浏览图库";
  }
  byId("result-title").textContent = title;
  byId("count").textContent = items.length ? "共 " + items.length + (hasResult ? " 项" : " 张") : "";
  byId("limit-label").hidden = !hasResult;
  byId("chart-panel").hidden = !hasResult;
  cards.classList.toggle("captions", hasResult && mode === "image");
  cards.replaceChildren(...items.slice(0, count).map((item, i) => makeCard(item, i, hasResult)));
  if (hasResult) {
    const chart = byId("chart");
    if (chart.src !== result.chart) chart.src = result.chart;
    chart.alt = "各图库编号的余弦相似度：" + [...items].sort((a, b) => a.id - b.id)
      .map(item => number(item.id) + " 为 " + item.score.toFixed(3)).join("，");
  }
}

function setImage(image) {
  if (preview.src) URL.revokeObjectURL(preview.src);
  preview.removeAttribute("src");
  selectedFile = image;
  if (image) preview.src = URL.createObjectURL(image);
  preview.hidden = !image;
  byId("upload-icon").toggleAttribute("hidden", !!image);
  byId("file-label").textContent = image ? image.name : "点击上传或拖入图片";
  byId("clear").hidden = !image;
  file.value = "";
}

function setMode(next) {
  cancelSearch();
  mode = next;
  result = null;
  const text = mode === "text";
  byId("text-mode").setAttribute("aria-pressed", String(text));
  byId("image-mode").setAttribute("aria-pressed", String(!text));
  byId("text-field").hidden = !text;
  byId("image-field").hidden = text;
  byId("examples").hidden = !text;
  byId("upload-note").hidden = text;
  byId("clear").hidden = text ? !query.value : !selectedFile;
  render();
}

async function search() {
  const text = mode === "text";
  if (text && !query.value.trim()) {
    query.focus();
    notify("请先输入图片描述。");
    return;
  }
  if (!text && !selectedFile) {
    file.click();
    return;
  }
  cancelSearch();
  const controller = new AbortController();
  pending = controller;
  const options = {method: "POST", signal: controller.signal};
  if (text) {
    options.headers = {"Content-Type": "application/json"};
    options.body = JSON.stringify({query: query.value.trim()});
  } else {
    options.body = new FormData();
    options.body.append("image", selectedFile);
  }
  setBusy(true);
  if (!result) {
    cards.replaceChildren();
    byId("result-title").textContent = "检索结果";
    notify("正在检索…", true);
  }
  try {
    const data = await request("/api/search/" + mode, options);
    if (pending !== controller) return;
    result = data;
    notify();
    render();
  } catch (error) {
    if (pending !== controller) return;
    result = null;
    render();
    notify(error.message);
  } finally {
    if (pending === controller) {
      pending = null;
      setBusy(false);
    }
  }
}

function upload(image) {
  if (!image) return;
  if (image.size > 15 * 1024 * 1024 || !["image/jpeg", "image/webp", "image/png"].includes(image.type)) {
    notify("请选择不超过 15 MB 的 JPG、PNG 或 WebP 图片。");
    return;
  }
  setMode("image");
  setImage(image);
  search();
}

async function searchFromGallery(item) {
  if (detail.open) detail.close();
  if (galleryPage()) {
    history.pushState(null, "", "#search");
    updatePage();
  }
  setMode("image");
  window.scrollTo(0, 0);
  const controller = new AbortController();
  pending = controller;
  try {
    const response = await fetch(item.image, {signal: controller.signal});
    if (!response.ok) throw new Error("图片读取失败。");
    const blob = await response.blob();
    if (controller === pending) {
      upload(new File([blob], "图库图片 " + number(item.id), {type: blob.type}));
    }
  } catch (error) {
    if (controller === pending) {
      pending = null;
      notify(error.message);
    }
  }
}

function updatePage() {
  cancelSearch();
  const inGallery = galleryPage();
  document.body.classList.toggle("library", inGallery);
  byId("search-box").hidden = inGallery;
  byId("add").hidden = !inGallery;
  byId(inGallery ? "nav-search" : "nav-gallery").removeAttribute("aria-current");
  byId(inGallery ? "nav-gallery" : "nav-search").setAttribute("aria-current", "page");
  render();
  window.scrollTo(0, 0);
}

async function refreshGallery() {
  gallery = await request("/api/gallery");
  byId("status-dot").classList.add("ready");
}

byId("query-form").addEventListener("submit", (event) => {
  event.preventDefault();
  search();
});
byId("text-mode").onclick = () => {
  if (mode !== "text") {
    setMode("text");
    if (query.value.trim()) search();
  }
  query.focus();
};
byId("image-mode").onclick = () => {
  if (mode !== "image") setMode("image");
};
byId("examples").addEventListener("click", (event) => {
  if (event.target.tagName !== "BUTTON") return;
  query.value = event.target.textContent;
  byId("clear").hidden = false;
  search();
});
query.addEventListener("input", () => {
  const wasSearching = Boolean(pending);
  cancelSearch();
  byId("clear").hidden = !query.value;
  if (!query.value.trim() || (wasSearching && !result)) {
    result = null;
    render();
  }
});
byId("clear").onclick = () => {
  if (mode === "text") {
    query.value = "";
    query.focus();
  } else {
    setImage(null);
  }
  setMode(mode);
};
byId("image-field").onclick = () => file.click();
file.onchange = () => upload(file.files[0]);
byId("field").ondragover = (event) => {
  event.preventDefault();
  byId("field").classList.add("drag");
};
byId("field").ondragleave = () => byId("field").classList.remove("drag");
byId("field").ondrop = (event) => {
  event.preventDefault();
  byId("field").classList.remove("drag");
  upload(event.dataTransfer.files[0]);
};
byId("pick-gallery").onclick = () => {
  setImage(null);
  setMode("image");
  cards.scrollIntoView({block: "start", behavior: "smooth"});
};
byId("search-photo").onclick = () => searchFromGallery(currentItem);
byId("limit").onchange = render;
for (const view of ["grid", "list"]) {
  byId(view + "-view").onclick = () => {
    cards.classList.toggle("list", view === "list");
    byId("grid-view").setAttribute("aria-pressed", String(view === "grid"));
    byId("list-view").setAttribute("aria-pressed", String(view === "list"));
  };
}

byId("help-open").onclick = () => byId("help-dialog").showModal();
byId("add").onclick = () => {
  byId("add-error").hidden = true;
  addDialog.showModal();
};
for (const dialog of document.querySelectorAll("dialog")) {
  dialog.querySelector(".close").onclick = () => dialog.close();
  dialog.addEventListener("click", (event) => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
  });
}
addForm.onsubmit = async (event) => {
  event.preventDefault();
  const button = addForm.querySelector("button");
  button.disabled = true;
  button.textContent = "正在编码…";
  byId("add-error").hidden = true;
  try {
    const item = await request("/api/gallery", {method: "POST", body: new FormData(addForm)});
    result = null;
    await refreshGallery();
    render();
    addDialog.close();
    addForm.reset();
    if (galleryPage()) showDetail(item);
  } catch (error) {
    byId("add-error").textContent = error.message;
    byId("add-error").hidden = false;
  } finally {
    button.disabled = false;
    button.textContent = "保存到图库";
  }
};

window.addEventListener("hashchange", updatePage);
updatePage();
refreshGallery().then(() => {
  if (pending) return;
  if (!galleryPage() && mode === "text" && query.value === "a panda") {
    search();
  } else {
    render();
  }
}).catch(() => notify("无法载入图库，请确认本地服务已启动后刷新页面。"));
