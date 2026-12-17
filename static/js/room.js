(() => {
  const tabs = document.querySelectorAll(".room-tabs button");
  const chat = document.querySelector(".room-chat");
  const channels = [...document.querySelectorAll(".room-channel")];
  const panel = button => document.getElementById(button.getAttribute("aria-controls"));
  let current = chat?.dataset.defaultChannel || channels[0]?.dataset.channel;

  function selectChannel(key) {
    const active = channels.find(button => button.dataset.channel === key) || channels[0];
    if (!active) return;
    current = active.dataset.channel;
    refresh(panel(active));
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
    const target = location.hash.slice(1);
    const reply = target.startsWith("application-") && document.getElementById(target);
    const active = [...tabs].find(tab => panel(tab).id === (reply ? "team" : target)) || tabs[0];
    for (const tab of tabs) {
      tab.classList.toggle("active", active === tab);
      tab.setAttribute("aria-pressed", String(active === tab));
      panel(tab).hidden = active !== tab;
    }
    if (reply) reply.scrollIntoView({block: "center"});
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
      chat.querySelector(".room-dialog:not([hidden]) input[name=message]")?.focus();
    };
  });

  const note = document.getElementById("chatNote");
  async function refresh(dialog) {
    if (!dialog || dialog.dataset.loading) return;
    dialog.dataset.loading = "1";
    const log = dialog.querySelector(".room-messages");
    const nearEnd = log.scrollHeight - log.clientHeight - log.scrollTop < 50;
    try {
      let more;
      do {
        const response = await fetch(dialog.dataset.url + "?after=" + (dialog.dataset.last || 0));
        if (!response.ok) throw new Error();
        const {messages} = await response.json();
        for (const message of messages) {
          const bubble = document.createElement("div");
          bubble.className = message.own ? "room-message own" : "room-message";
          const meta = document.createElement("small");
          const date = new Date(message.time).toLocaleString("ru-RU", {dateStyle:"short", timeStyle:"short"});
          meta.textContent = (message.own ? "Вы" : message.name) + " · " + date;
          const body = document.createElement("p");
          body.textContent = message.body;
          bubble.append(meta, body);
          log.append(bubble);
          dialog.dataset.last = message.id;
        }
        more = messages.length === 100;
      } while (more && !dialog.hidden);
      if (nearEnd) log.scrollTop = log.scrollHeight;
      if (note.dataset.network) {
        note.textContent = "";
        delete note.dataset.network;
      }
    } catch {
      note.dataset.network = "1";
      note.textContent = "Не удалось обновить историю. Повторяем подключение…";
    } finally {
      delete dialog.dataset.loading;
    }
  }

  for (const button of channels) button.onclick = () => selectChannel(button.dataset.channel);
  for (const form of document.querySelectorAll(".room-composer")) {
    const input = form.elements.message;
    const submit = form.querySelector("button");
    let retry;
    form.onsubmit = async event => {
      event.preventDefault();
      if (submit.disabled || !input.value.trim()) return;
      const dialog = form.closest(".room-dialog");
      const data = new FormData(form);
      if (retry?.text !== input.value) retry = {text: input.value, id: crypto.randomUUID()};
      data.set("client_id", retry.id);
      submit.disabled = true;
      try {
        const response = await fetch(dialog.dataset.url, {method: "POST", body: data});
        if (!response.ok || !(await response.json()).id) throw new Error();
        if (input.value === retry.text) input.value = "";
        retry = null;
        note.textContent = "";
        await refresh(dialog);
      } catch {
        note.textContent = "Не удалось отправить сообщение. Попробуйте ещё раз.";
      } finally {
        submit.disabled = false;
      }
    };
  }
  function poll() {
    if (!document.hidden && chat && !chat.closest("section[hidden]")) {
      refresh(chat.querySelector(".room-dialog:not([hidden])"));
    }
  }
  if (chat) {
    setInterval(poll, 2500);
    document.addEventListener("visibilitychange", poll);
  }
  showTab();
})();
