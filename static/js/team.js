(() => {
  const box = document.querySelector(".team-picker");
  const input = box.querySelector("#team-query");
  const team = box.querySelector("[name=team]");
  const picked = box.querySelector("#picked");
  const results = box.querySelector("#matches");
  const names = new Set(team.value.split(",").map(s => s.trim()).filter(Boolean));
  function button(parent, label, action) {
    const item = document.createElement("button");
    item.type = "button";
    item.className = "outline";
    item.textContent = label;
    item.onclick = () => { action(); render(); input.focus(); };
    parent.append(item);
  }
  function render() {
    picked.replaceChildren();
    results.replaceChildren();
    team.value = [...names].join(",");
    for (const name of names) button(picked, "@" + name + " ×", () => names.delete(name));
  }
  let timer;
  input.oninput = () => {
    clearTimeout(timer);
    results.replaceChildren();
    const value = input.value.trim();
    if (!value) return;
    timer = setTimeout(async () => {
      try {
        const response = await fetch(box.dataset.search + "?q=" + encodeURIComponent(value));
        const users = await response.json();
        if (input.value.trim() !== value) return;
        results.replaceChildren();
        for (const name of users) {
          if (!names.has(name)) button(results, "@" + name, () => { names.add(name); input.value = ""; });
        }
        if (!results.childElementCount) results.textContent = "Нет совпадений";
      } catch {
        results.textContent = "Не удалось загрузить список";
      }
    }, 200);
  };
  input.onkeydown = event => {
    if (event.key === "Enter") {
      event.preventDefault();
      results.querySelector("button")?.click();
    }
  };
  render();
})();
