document.querySelectorAll("form[data-submit-form]").forEach((form) => {
  form.addEventListener("submit", (event) => {
    if (form.dataset.submitting) {
      event.preventDefault();
      return;
    }

    const button = event.submitter;
    if (!button || button.disabled) return;

    form.dataset.submitting = "true";
    // A named submit button must stay enabled so its value is sent with the form.
    if (!button.name) button.disabled = true;

    button.setAttribute("aria-busy", "true");
    button.dataset.originalText = button.textContent;
    button.textContent = "Отправляем…";
  });
});

window.addEventListener("pageshow", () => {
  document.querySelectorAll("form[data-submit-form][data-submitting]").forEach((form) => {
    delete form.dataset.submitting;
    const button = form.querySelector('button[type="submit"][data-original-text]');
    if (!button) return;
    button.disabled = false;
    button.removeAttribute("aria-busy");
    button.textContent = button.dataset.originalText;
    delete button.dataset.originalText;
  });
});
