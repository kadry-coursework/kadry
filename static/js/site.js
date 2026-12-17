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

const el = id => document.getElementById(id);
document.querySelectorAll("[data-dialog]").forEach(button => {
  button.onclick = () => el(button.dataset.dialog).showModal();
});
document.querySelectorAll("dialog .close").forEach(button => {
  button.onclick = () => button.closest("dialog").close();
});

if (el("auth")) {
  const form = el("authForm");
  const error = form.querySelector('[role="alert"]');
  let loginMode;

  function authRender(login) {
    loginMode = login;
    error.textContent = "";
    form.action = login ? form.dataset.login : form.dataset.register;
    form.elements.password.autocomplete = login ? "current-password" : "new-password";
    form.elements.password.minLength = login ? 1 : 8;
    form.elements.mode.disabled = login;
    el("authModeLabel").classList.toggle("hidden", login);
    form.elements.email.disabled = login;
    el("emailLabel").classList.toggle("hidden", login);
    el("nickTitle").textContent = login ? "Никнейм" : "Уникальный никнейм";
    el('authTitle').textContent = loginMode ? 'Войти в аккаунт' : 'Ваше творческое пространство.';
    el('authText').textContent = loginMode
      ? 'Войдите, чтобы продолжить работу в своём профиле.'
      : 'Выберите режим, с которого хотите начать. После регистрации вы откроете свой профиль.';
    el('authSubmit').textContent = loginMode ? 'Войти' : 'Создать аккаунт';
    el('switchAuth').textContent = loginMode ? 'Нет аккаунта? Зарегистрироваться' : 'Уже есть аккаунт? Войти';
  }
  el('switchAuth').onclick = () => { authRender(!loginMode); };

  function openAuth(action, role = "creator", next = "") {
    form.elements.next.value = next;
    form.elements.mode.value = role;
    authRender(action === "login");
    el("auth").showModal();
    (loginMode ? form.elements.nickname : form.elements.email).focus();
  }

  document.querySelectorAll("[data-auth], [data-role]").forEach(trigger => {
    trigger.onclick = event => {
      event.preventDefault();
      openAuth(trigger.dataset.auth || "login", trigger.dataset.role, trigger.pathname ? trigger.pathname + trigger.search : "");
    };
  });

  const url = new URL(location.href);
  if (["login", "register"].includes(url.searchParams.get("auth"))) {
    openAuth(url.searchParams.get("auth"), url.searchParams.get("mode") || "creator", url.searchParams.get("next") || "");
    url.searchParams.delete("mode");
    url.searchParams.delete("next");
    url.searchParams.delete("auth");
    history.replaceState(null, "", url);
  }

  document.querySelectorAll("[data-auth-form]").forEach(source => {
    source.onsubmit = async event => {
      event.preventDefault();
      if (source !== form) {
        openAuth("register");
        for (const [key, value] of new FormData(source)) form.elements[key].value = value;
      }
      const submit = el("authSubmit");
      if (submit.disabled) return;
      submit.disabled = el("switchAuth").disabled = true;
      error.textContent = "";
      try {
        const response = await fetch(form.action, {
          method: "POST", body: new FormData(form), headers: {Accept: "application/json"}
        });
        const result = await response.json();
        if (response.ok && result.redirect) location.assign(result.redirect);
        else error.textContent = Object.values(result.errors).flat().join(" ");
      } catch {
        error.textContent = "Не удалось отправить форму. Обновите страницу и попробуйте ещё раз.";
      } finally {
        submit.disabled = el("switchAuth").disabled = false;
      }
    };
  });
  el("auth").onclose = () => form.reset();
}

const feed = el("work-feed");
if (feed && feed.children.length < 2) {
  document.querySelector(".work-arrows").hidden = true;
} else if (feed) {
  const buttons = document.querySelectorAll(".work-arrows button");
  function update() {
    buttons[0].disabled = feed.scrollLeft < 2;
    buttons[1].disabled = feed.scrollLeft + feed.clientWidth >= feed.scrollWidth - 2;
  }
  buttons.forEach((button, index) => {
    button.onclick = () => feed.scrollBy({
      left: (index ? 1 : -1) * (feed.children[1].offsetLeft - feed.children[0].offsetLeft),
      behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth"
    });
  });
  feed.onscroll = update;
  new ResizeObserver(update).observe(feed);
  update();
}
