document.addEventListener("DOMContentLoaded", () => {
  const modalWrap = document.getElementById("menuModal");
  if (!modalWrap) return;

  const backdrop = document.getElementById("modalBackdrop");
  const panel = document.getElementById("modalPanel");
  const closeButton = document.getElementById("modalClose");
  const image = document.getElementById("modalImage");
  const title = document.getElementById("modalTitle");
  const description = document.getElementById("modalDescription");
  const price = document.getElementById("modalPrice");
  const variantsContainer = document.getElementById("modalVariants");
  let lastFocused = null;

  function appendVariant(name, variantPrice) {
    const row = document.createElement("div");
    const nameElement = document.createElement("span");
    const priceElement = document.createElement("span");
    row.className = "flex items-center justify-between border-b border-gray-200 pb-1";
    nameElement.className = "font-medium text-gray-800";
    priceElement.className = "text-asian-red font-semibold";
    nameElement.textContent = name;
    priceElement.textContent = variantPrice;
    row.append(nameElement, priceElement);
    variantsContainer.appendChild(row);
  }

  function openModal(button) {
    image.src = button.dataset.image || "";
    image.alt = button.dataset.title || "";
    title.textContent = button.dataset.title || "";
    price.textContent = button.dataset.price || "";
    description.textContent = button.dataset.description || "";

    variantsContainer.replaceChildren();
    const variants = (button.dataset.variants || "")
      .split(";")
      .map((entry) => entry.trim())
      .filter(Boolean);
    variants.forEach((entry) => {
      const separator = entry.indexOf("|");
      appendVariant(
        separator === -1 ? entry : entry.slice(0, separator),
        separator === -1 ? "" : entry.slice(separator + 1),
      );
    });
    variantsContainer.classList.toggle("hidden", variants.length === 0);

    modalWrap.classList.remove("hidden");
    modalWrap.classList.add("flex");
    modalWrap.setAttribute("aria-hidden", "false");
    document.body.classList.add("body-modal-open");
    panel.setAttribute("aria-hidden", "false");
    panel.style.opacity = "0";
    panel.style.transform = "translateY(-8px) scale(.98)";
    requestAnimationFrame(() => {
      panel.style.opacity = "1";
      panel.style.transform = "translateY(0) scale(1)";
    });
    lastFocused = document.activeElement;
    closeButton.focus();
  }

  function closeModal() {
    panel.style.opacity = "0";
    panel.style.transform = "translateY(-8px) scale(.98)";
    setTimeout(() => {
      modalWrap.classList.add("hidden");
      modalWrap.classList.remove("flex");
      modalWrap.setAttribute("aria-hidden", "true");
      document.body.classList.remove("body-modal-open");
      panel.style.opacity = "";
      panel.style.transform = "";
      if (lastFocused) lastFocused.focus();
    }, 240);
  }

  document.addEventListener("click", (event) => {
    const button = event.target.closest(".modal-open");
    if (!button) return;
    event.preventDefault();
    openModal(button);
  });
  backdrop.addEventListener("click", closeModal);
  closeButton.addEventListener("click", closeModal);
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !modalWrap.classList.contains("hidden")) closeModal();
  });
});
