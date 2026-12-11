document.querySelectorAll("form[data-submit-form]").forEach((form) => {
  form.addEventListener("submit", () => {
    const button = form.querySelector('button[type="submit"]');
    if (!button || button.disabled) return;
    button.disabled = true;
    button.setAttribute("aria-busy", "true");
    button.dataset.originalText = button.textContent;
    button.textContent = "Отправляем…";
  });
});

window.addEventListener("pageshow", () => {
  document.querySelectorAll('form[data-submit-form] button[type="submit"][data-original-text]').forEach((button) => {
    button.disabled = false;
    button.removeAttribute("aria-busy");
    button.textContent = button.dataset.originalText;
    delete button.dataset.originalText;
  });
});
