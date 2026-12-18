(() => {
  const tabs = [...document.querySelectorAll(".cp-tabs button")];
  if (tabs.length) {
    function showTab() {
      const current = tabs.find(tab => tab.dataset.section === location.hash.slice(1)) || tabs[0];
      for (const tab of tabs) {
        tab.setAttribute("aria-pressed", String(tab === current));
        document.getElementById(tab.dataset.section).hidden = tab !== current;
      }
    }
    document.querySelectorAll("[data-section]").forEach(button => {
      button.onclick = () => {
        history.replaceState(null, "", "#" + button.dataset.section);
        showTab();
      };
    });
    const reopened = document.querySelector("[data-service-reopen]");
    if (reopened) history.replaceState(null, "", reopened.dataset.serviceReopen);
    showTab();
    window.addEventListener("hashchange", showTab);
    document.querySelectorAll("[data-service-dialog]").forEach(link => {
      link.addEventListener("click", event => {
        const dialog = document.getElementById(link.dataset.serviceDialog);
        if (!dialog?.showModal || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
        event.preventDefault();
        dialog.showModal();
      });
    });
    document.querySelectorAll("[data-service-cancel]").forEach(button => {
      button.addEventListener("click", () => button.closest("dialog").close());
    });
    if (reopened?.showModal) {
      reopened.showModal();
      reopened.querySelector('[aria-invalid="true"]')?.focus();
    }
    return;
  }

  const form = document.getElementById("modeProfileForm");
  if (!form) return;
  const file = form.elements.avatar;
  const photo = document.querySelector("#epPhoto img");
  const pick = document.getElementById("epPick");
  const remove = document.getElementById("epRemove");
  const error = document.getElementById("epError");
  const original = photo.getAttribute("src");
  let preview;

  function display(url) {
    if (preview) URL.revokeObjectURL(preview);
    preview = url?.startsWith("blob:") ? url : null;
    if (url) photo.src = url;
    else photo.removeAttribute("src");
    photo.hidden = remove.hidden = !url;
    photo.nextElementSibling.hidden = Boolean(url);
    pick.textContent = url ? "Изменить фото" : "Добавить фото";
  }

  pick.onclick = () => file.click();
  remove.onclick = () => {
    file.value = "";
    form.elements.remove_avatar.checked = true;
    error.textContent = "";
    display(null);
  };
  file.onchange = async () => {
    const image = file.files[0];
    if (!image) return;
    error.textContent = "";
    try {
      if (image.size > 500 * 1024 || !["image/jpeg", "image/png", "image/webp"].includes(image.type)) {
        throw new Error();
      }
      const bitmap = await createImageBitmap(image);
      bitmap.close();
      if (image !== file.files[0]) return;
      form.elements.remove_avatar.checked = false;
      display(URL.createObjectURL(image));
    } catch {
      file.value = "";
      display(form.elements.remove_avatar.checked ? null : original);
      error.textContent = "Выберите корректное изображение JPG, JPEG, PNG или WebP до 500 КБ.";
    }
  };

  const roles = form.querySelectorAll(".ep-role");
  function selectRole(mode) {
    form.elements.mode.value = mode;
    document.getElementById("epSpecs").hidden = mode !== "creator";
    document.getElementById("epCompany").hidden = mode !== "customer";
    for (const button of roles) {
      const active = button.dataset.key === mode;
      document.getElementById("epBio-" + button.dataset.key).hidden = !active;
      button.setAttribute("aria-pressed", String(active));
      button.querySelector("i").textContent = active ? "Активный　✓" : "⇆";
    }
  }
  for (const button of roles) {
    button.onclick = () => {
      const top = button.getBoundingClientRect().top;
      selectRole(button.dataset.key);
      window.scrollBy({top: button.getBoundingClientRect().top - top, behavior: "instant"});
    };
  }
  selectRole(form.elements.mode.value);

  for (const bio of form.querySelectorAll("textarea")) {
    const counter = bio.closest("label").querySelector(".ep-counter");
    bio.oninput = () => counter.textContent = bio.value.length + " / 500";
    bio.oninput();
  }

  const list = document.getElementById("epList");
  if (!list) return;
  const toggle = document.getElementById("epToggle");
  const chips = document.getElementById("epChips");
  document.querySelector(".ep-select").onclick = () => {
    list.hidden = !list.hidden;
    toggle.setAttribute("aria-expanded", String(!list.hidden));
  };
  function renderChips() {
    chips.replaceChildren();
    for (const option of list.querySelectorAll("input:checked")) {
      const chip = document.createElement("button");
      chip.type = "button";
      chip.textContent = option.value + " ×";
      chip.onclick = event => {
        event.stopPropagation();
        option.checked = false;
        renderChips();
      };
      chips.append(chip);
    }
    if (!chips.childElementCount) chips.textContent = "Выберите специализации";
  }
  list.onchange = renderChips;
  renderChips();
})();
