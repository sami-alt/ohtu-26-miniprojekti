(() => {
  const root = document.documentElement;

  try {
    if (localStorage.getItem("theme") === "dark") {
      root.dataset.theme = "dark";
    }
  } catch {
    // Keep the default theme when storage is unavailable.
  }

  document.addEventListener("DOMContentLoaded", () => {
    const themeSelect = document.querySelector("#theme-select");
    themeSelect.value = root.dataset.theme;

    themeSelect.addEventListener("change", () => {
      root.dataset.theme = themeSelect.value;

      try {
        localStorage.setItem("theme", themeSelect.value);
      } catch {
        // The selected theme still applies to the current page.
      }
    });
  });
})();
