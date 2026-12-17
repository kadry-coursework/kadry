(() => {
  const box = document.getElementById("positions");
  const total = document.getElementById("id_positions-TOTAL_FORMS");
  const add = document.getElementById("add-position");
  function update() {
    const rows = [...box.children];
    total.value = rows.length;
    add.disabled = rows.length >= Number(document.getElementById("id_positions-MAX_NUM_FORMS").value);
    rows.forEach((row, i) => {
      for (const field of row.querySelectorAll("[for],[name],[id]")) {
        for (const key of ["for", "name", "id"]) {
          if (field.hasAttribute(key)) {
            field.setAttribute(key, field.getAttribute(key).replace(/positions-(?:\d+|__prefix__)-/, 'positions-' + i + '-'));
          }
        }
      }
      const remove = row.querySelector("[data-remove]");
      remove.hidden = rows.length === 1;
      remove.onclick = () => { if (box.children.length > 1) row.remove(); update(); };
    });
  }
  add.onclick = () => {
    box.append(document.getElementById("new-position").content.cloneNode(true));
    update();
  };
  update();
})();
