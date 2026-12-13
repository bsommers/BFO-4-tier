// Copy buttons, catalog search and filters, and the image lightbox.
for (const button of document.querySelectorAll("[data-copy]")) {
  button.addEventListener("click", async () => {
    await navigator.clipboard.writeText(button.dataset.copy);
    button.textContent = "Copied";
    setTimeout(() => (button.textContent = "Copy"), 1200);
  });
}

const search = document.getElementById("search");
let category = "all";
function filter() {
  const words = search.value.trim().toLowerCase();
  let shown = 0;
  for (const item of document.querySelectorAll(".item")) {
    item.hidden =
      (category !== "all" && item.dataset.category !== category) ||
      !item.textContent.toLowerCase().includes(words);
    if (!item.hidden) shown += 1;
  }
  document.getElementById("none").hidden = shown > 0;
}
search.addEventListener("input", filter);
for (const pill of document.querySelectorAll(".pill")) {
  pill.addEventListener("click", () => {
    category = pill.dataset.filter;
    for (const other of document.querySelectorAll(".pill")) {
      other.setAttribute("aria-pressed", String(other === pill));
    }
    filter();
  });
}

const lightbox = document.getElementById("lightbox");
for (const button of document.querySelectorAll(".zoom")) {
  button.addEventListener("click", () => {
    const image = button.querySelector("img");
    Object.assign(lightbox.querySelector("img"), { src: image.src, alt: image.alt });
    lightbox.showModal();
  });
}
