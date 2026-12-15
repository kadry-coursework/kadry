(() => {
  const tabs = document.querySelectorAll(".room-tabs button");
  const chat = document.querySelector(".room-chat");
  const channels = [...document.querySelectorAll(".room-channel")];
  const panel = button => document.getElementById(button.getAttribute("aria-controls"));
  let current = chat?.dataset.organizer === "no" ? "owner" : channels[0]?.dataset.channel;

  function selectChannel(key) {
    const active = channels.find(button => button.dataset.channel === key) || channels[0];
    if (!active) return;
    current = active.dataset.channel;
    for (const button of channels) {
      button.classList.toggle("selected", button === active);
      button.setAttribute("aria-pressed", String(button === active));
      panel(button).hidden = button !== active;
    }
    const log = panel(active).querySelector(".room-messages");
    log.scrollTop = log.scrollHeight;
    const list = active.parentElement;
    if (list.scrollHeight > list.clientHeight) {
      list.scrollTop += active.getBoundingClientRect().top - list.getBoundingClientRect().top - 45;
    }
  }

  function showTab() {
    const active = [...tabs].find(tab => panel(tab).id === location.hash.slice(1)) || tabs[0];
    for (const tab of tabs) {
      tab.classList.toggle("active", active === tab);
      tab.setAttribute("aria-pressed", String(active === tab));
      panel(tab).hidden = active !== tab;
    }
    if (panel(active).id === "chat") selectChannel(current);
  }

  function navigate(id) {
    if (location.hash !== "#" + id) history.pushState(null, "", "#" + id);
    showTab();
  }

  for (const tab of tabs) tab.onclick = () => navigate(panel(tab).id);
  window.addEventListener("popstate", showTab);
  window.addEventListener("hashchange", showTab);
  document.querySelectorAll("[data-write]").forEach(button => {
    button.onclick = () => {
      current = button.dataset.write;
      navigate("chat");
      chat.querySelector(".room-dialog:not([hidden]) input").focus();
    };
  });

  function appendMessage(log, message) {
    const bubble = document.createElement("div");
    bubble.className = "room-message own";
    const meta = document.createElement("small");
    meta.textContent = "Вы · " + message.time;
    const body = document.createElement("p");
    body.textContent = message.text;
    bubble.append(meta, body);
    log.append(bubble);
  }

  function storageWarning() {
    document.getElementById("chatNote").textContent =
      "Деморежим. Хранилище недоступно. Сообщения видны только до перезагрузки страницы.";
  }

  for (const button of channels) {
    const channel = button.dataset.channel;
    button.onclick = () => selectChannel(channel);
    const dialog = panel(button);
    const form = dialog.querySelector("form");
    const log = dialog.querySelector(".room-messages");
    const key = JSON.stringify(["kadry-demo", chat.dataset.user, chat.dataset.organizer, chat.dataset.task, channel]);
    const messages = [];
    try {
      for (const item of JSON.parse(sessionStorage.getItem(key) || "[]")) {
        if (typeof item?.text !== "string" || typeof item.time !== "string") continue;
        messages.push(item);
        appendMessage(log, item);
      }
    } catch {
      storageWarning();
    }

    form.onsubmit = event => {
      event.preventDefault();
      const input = form.elements.message;
      const text = input.value.trim();
      if (!text) return;
      const time = new Date().toLocaleTimeString("ru-RU", {hour: "2-digit", minute: "2-digit"});
      const message = {text, time};
      messages.push(message);
      appendMessage(log, message);
      try {
        sessionStorage.setItem(key, JSON.stringify(messages));
      } catch {
        storageWarning();
      }
      input.value = "";
      input.focus();
      log.scrollTop = log.scrollHeight;
    };
  }
  showTab();
})();
