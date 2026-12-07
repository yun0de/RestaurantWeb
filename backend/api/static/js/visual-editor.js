(() => {
  const form = document.querySelector("#visual-editor");
  const pages = JSON.parse(document.querySelector("#visual-pages").textContent);
  const page = form.elements.page;
  const image = form.elements.image;
  const preview = document.querySelector("#menu-preview");
  const label = document.querySelector("#preview-label");
  const status = form.querySelector('[role="status"]');
  const button = form.querySelector("button");
  let reader;
  function refresh() {
    if (reader) reader.abort();
    const file = image.files[0];
    image.setCustomValidity(file && file.size > 5 * 1024 * 1024 ? "Choose an image up to 5 MB." : "");
    preview.src = pages[Number(page.value) - 1].url;
    label.textContent = "Published page";
    status.textContent = "";
    if (file && image.reportValidity()) {
      reader = new FileReader();
      reader.onload = () => {
        preview.src = reader.result;
        label.textContent = "Preview before publishing";
      };
      reader.readAsDataURL(file);
    }
  }
  page.addEventListener("change", () => { image.value = ""; refresh(); });
  image.addEventListener("change", refresh);
  refresh();
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const data = new FormData(form);
    button.disabled = page.disabled = image.disabled = true;
    status.textContent = "Publishing…";
    try {
      const response = await fetch(form.action, {method: "POST", body: data, headers: {Accept: "application/json"}});
      if (!response.headers.get("content-type")?.includes("application/json")) {
        throw new Error(response.status === 413 ? "Image too large." : "Check your session and try again.");
      }
      const result = await response.json();
      if (!response.ok) throw new Error(result.error);
      pages[result.page - 1].url = result.url;
      image.value = "";
      refresh();
      status.textContent = "Page " + result.page + " published.";
    } catch (error) {
      status.textContent = error.message || "Upload failed. Try again.";
    } finally {
      button.disabled = page.disabled = image.disabled = false;
    }
  });
})();
