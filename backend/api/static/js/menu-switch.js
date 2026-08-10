document.addEventListener("DOMContentLoaded", () => {
  const buttons = document.querySelectorAll(".menu-btn");
  const contents = document.querySelectorAll(".menu-content");

  function activateMenu(targetId, updateHash = true) {
    const targetButton = document.querySelector(`.menu-btn[data-target="${targetId}"]`);
    const targetContent = document.getElementById(targetId);
    if (!targetButton || !targetContent) return;

    buttons.forEach((button) => button.classList.remove("active"));
    contents.forEach((content) => content.classList.add("hidden"));
    targetButton.classList.add("active");
    targetContent.classList.remove("hidden");

    if (updateHash && window.location.hash !== `#${targetId}`) {
      history.replaceState(null, "", `#${targetId}`);
    }
  }

  buttons.forEach((button) => {
    button.addEventListener("click", () => activateMenu(button.dataset.target));
  });
  activateMenu(window.location.hash === "#menu-pdf" ? "menu-pdf" : "menu-html", false);
});
