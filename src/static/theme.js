(() => {
  const root = document.documentElement;

  try {
    const savedTheme = localStorage.getItem("theme");
    if (["light", "dark", "plum", "forest"].includes(savedTheme)) {
      root.dataset.theme = savedTheme;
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
