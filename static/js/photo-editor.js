for (const editor of document.querySelectorAll("[data-photo-editor]")) {
  for (const card of editor.querySelectorAll("[data-photo-card]")) {
    const input = card.querySelector("input[type=file]");
    const preview = card.querySelector(".photo-editor-preview");
    const image = preview.querySelector("img");
    const original = image.getAttribute("src");
    const remove = card.querySelector("[data-remove-file] input");
    const clear = card.querySelector("[data-clear-file]");
    let url;

    function update() {
      if (url) URL.revokeObjectURL(url);
      const file = input.files[0];
      url = file ? URL.createObjectURL(file) : "";
      if (url || original) image.src = url || original;
      else image.removeAttribute("src");
      preview.hidden = Boolean(remove?.checked) || !(url || original);
      if (remove) remove.nextElementSibling.textContent = remove.checked ? "Вернуть фото" : "Удалить";
      if (clear) clear.hidden = !file;
    }

    input.addEventListener("change", () => {
      if (remove && input.files.length) remove.checked = false;
      update();
    });
    remove?.addEventListener("change", () => {
      if (remove.checked) input.value = "";
      update();
    });
    clear?.addEventListener("click", () => {
      input.value = "";
      update();
      input.focus();
    });
    update();
  }

  const input = editor.querySelector("input[type=file][multiple]");
  const uploads = editor.querySelector("[data-photo-uploads]");
  const status = editor.querySelector("[data-photo-status]");
  const limit = uploads.hasAttribute("data-portrait") ? 2 : 3;
  const selected = [];

  function render() {
    const transfer = new DataTransfer();
    for (const image of uploads.querySelectorAll("img")) URL.revokeObjectURL(image.src);
    uploads.replaceChildren();
    selected.forEach((file, index) => {
      transfer.items.add(file);
      const card = document.createElement("div");
      card.className = "photo-editor";
      if (uploads.hasAttribute("data-portrait")) card.classList.add("photo-editor-portrait");
      const preview = document.createElement("div");
      preview.className = "photo-editor-preview";
      const image = new Image();
      image.src = URL.createObjectURL(file);
      image.alt = file.name;
      preview.append(image);
      const remove = document.createElement("button");
      remove.type = "button";
      remove.className = "outline";
      remove.textContent = "Удалить";
      remove.onclick = () => {
        selected.splice(index, 1);
        render();
        input.focus();
      };
      card.append(preview, remove);
      uploads.append(card);
    });
    input.files = transfer.files;
    status.textContent = "";
  }

  input.addEventListener("change", () => {
    const added = Array.from(input.files);
    if (selected.length + added.length > limit) {
      render();
      status.textContent = "Можно выбрать до " + limit + " фотографий.";
      return;
    }
    selected.push(...added);
    render();
  });
}
