/* ConiTech — interacciones de la web (sin dependencias). */
(() => {
  "use strict";

  const WHATSAPP = "51941393854";
  const CORREO = "luis.apaza@conitechperu.com";
  // Clave pública de Web3Forms (web3forms.com) asociada a CORREO. Vacía = el formulario abre el correo del visitante.
  const WEB3FORMS_KEY = "65ef8867-3ac8-4823-82da-e4b84dabba84";
  const $ = (sel, ctx = document) => ctx.querySelector(sel);
  const $$ = (sel, ctx = document) => [...ctx.querySelectorAll(sel)];

  /* ---------- Cabecera: sombra al hacer scroll ---------- */
  const header = $("#header");
  const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 8);
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- Menú móvil ---------- */
  const toggle = $("#nav-toggle");
  const nav = $("#nav");
  const setMenu = (open) => {
    toggle.setAttribute("aria-expanded", String(open));
    toggle.setAttribute("aria-label", open ? "Cerrar menú" : "Abrir menú");
    nav.classList.toggle("is-open", open);
  };
  toggle.addEventListener("click", () => setMenu(toggle.getAttribute("aria-expanded") !== "true"));
  $$("a", nav).forEach((a) => a.addEventListener("click", () => setMenu(false)));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") setMenu(false); });

  /* ---------- Enlace activo según la sección visible ---------- */
  const links = $$(".nav__list a");
  const sections = links.map((a) => $(a.getAttribute("href"))).filter(Boolean);
  if ("IntersectionObserver" in window) {
    const spy = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        links.forEach((a) => a.classList.toggle("is-active", a.getAttribute("href") === `#${entry.target.id}`));
      });
    }, { rootMargin: "-45% 0px -50% 0px" });
    sections.forEach((s) => spy.observe(s));
  }

  /* ---------- Pestañas de proyectos (patrón ARIA tabs) ---------- */
  const tabs = $$('[role="tab"]');
  const selectTab = (tab, focus = false) => {
    tabs.forEach((t) => {
      const selected = t === tab;
      t.setAttribute("aria-selected", String(selected));
      t.tabIndex = selected ? 0 : -1;
      $(`#${t.getAttribute("aria-controls")}`).hidden = !selected;
    });
    if (focus) tab.focus();
    tab.scrollIntoView({ block: "nearest", inline: "nearest" });
  };
  tabs.forEach((tab, i) => {
    tab.addEventListener("click", () => selectTab(tab));
    tab.addEventListener("keydown", (e) => {
      const moves = { ArrowRight: 1, ArrowLeft: -1 };
      if (e.key in moves) {
        e.preventDefault();
        selectTab(tabs[(i + moves[e.key] + tabs.length) % tabs.length], true);
      } else if (e.key === "Home") { e.preventDefault(); selectTab(tabs[0], true); }
      else if (e.key === "End") { e.preventDefault(); selectTab(tabs[tabs.length - 1], true); }
    });
  });

  // "Ver desarrollo" en las tarjetas abre la pestaña correspondiente
  $$("[data-goto]").forEach((link) => {
    link.addEventListener("click", () => {
      const tab = $(`#tab-${link.dataset.goto}`);
      if (tab) selectTab(tab);
    });
  });

  /* ---------- Visor de capturas ---------- */
  const lightbox = $("#lightbox");
  const lightboxImg = $("img", lightbox);
  $$("[data-zoom]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const img = $("img", btn);
      lightboxImg.src = img.currentSrc || img.src;
      lightboxImg.alt = img.alt;
      if (typeof lightbox.showModal === "function") lightbox.showModal();
      else window.open(lightboxImg.src, "_blank", "noopener");
    });
  });
  $(".lightbox__close").addEventListener("click", () => lightbox.close());
  lightbox.addEventListener("click", (e) => { if (e.target === lightbox) lightbox.close(); });

  /* ---------- Formulario → correo (Web3Forms) o WhatsApp ---------- */
  const form = $("#form-contacto");
  const error = $("#form-error");
  const status = $("#form-status");
  const btnEnviar = $("#form-enviar");
  const EMAIL_OK = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

  const leer = () => {
    const d = Object.fromEntries(new FormData(form));
    Object.keys(d).forEach((k) => { d[k] = String(d[k] || "").trim(); });
    return d;
  };
  const validar = (data, campos) => {
    let valid = true;
    campos.forEach((name) => {
      const malo = !data[name] || (name === "correo" && !EMAIL_OK.test(data[name]));
      form.elements[name].setAttribute("aria-invalid", String(malo));
      if (malo) valid = false;
    });
    error.hidden = valid;
    if (!valid) form.querySelector('[aria-invalid="true"]').focus();
    return valid;
  };
  const aviso = (texto, ok) => {
    status.textContent = texto;
    status.className = `form__status ${ok ? "is-ok" : "is-error"}`;
    status.hidden = false;
  };

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    status.hidden = true;
    const data = leer();
    if (!validar(data, ["nombre", "correo", "mensaje"])) return;
    if (form.elements.botcheck.checked) return; // bot

    const asunto = `Nuevo contacto web: ${data.nombre}${data.empresa ? ` (${data.empresa})` : ""}`;
    if (!WEB3FORMS_KEY) {
      // Sin clave configurada: abre el programa de correo del visitante con el mensaje listo
      const cuerpo = `Nombre: ${data.nombre}\nEmpresa: ${data.empresa || "-"}\nCorreo: ${data.correo}\n` +
        `Celular: ${data.celular || "-"}\nMe interesa: ${data.interes}\n\n${data.mensaje}`;
      window.location.href = `mailto:${CORREO}?subject=${encodeURIComponent(asunto)}&body=${encodeURIComponent(cuerpo)}`;
      return;
    }

    const label = $("span", btnEnviar);
    btnEnviar.disabled = true;
    label.textContent = "Enviando…";
    try {
      const res = await fetch("https://api.web3forms.com/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({
          access_key: WEB3FORMS_KEY,
          subject: asunto,
          from_name: "Web ConiTech",
          replyto: data.correo,
          Nombre: data.nombre,
          Empresa: data.empresa || "-",
          Correo: data.correo,
          Celular: data.celular || "-",
          "Le interesa": data.interes,
          Mensaje: data.mensaje,
        }),
      });
      const json = await res.json().catch(() => ({}));
      if (!res.ok || !json.success) throw new Error(json.message || res.status);
      form.reset();
      aviso("¡Gracias! Recibimos tu mensaje y te responderemos a tu correo muy pronto.", true);
    } catch (err) {
      aviso("No pudimos enviar tu mensaje. Inténtalo otra vez o escríbenos por WhatsApp.", false);
    } finally {
      btnEnviar.disabled = false;
      label.textContent = "Enviar mensaje";
    }
  });

  $("#form-wa").addEventListener("click", () => {
    status.hidden = true;
    const data = leer();
    if (!validar(data, ["nombre", "mensaje"])) return;
    const lines = [
      "Hola ConiTech 👋",
      `Soy ${data.nombre}${data.empresa ? ` de ${data.empresa}` : ""}.`,
      `Me interesa: ${data.interes}.`,
      "",
      data.mensaje,
    ];
    const url = `https://wa.me/${WHATSAPP}?text=${encodeURIComponent(lines.join("\n"))}`;
    window.open(url, "_blank", "noopener");
  });
  $$("input, textarea", form).forEach((el) =>
    el.addEventListener("input", () => el.removeAttribute("aria-invalid")));

  /* ---------- Aparición suave al hacer scroll ---------- */
  const revealables = $$(".section__head, .compare__col, .pillar, .card, .custom, .step, .client, .faq details, .form");
  if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
    revealables.forEach((el) => el.classList.add("reveal"));
    const io = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        io.unobserve(entry.target);
      });
    }, { rootMargin: "0px 0px -8% 0px" });
    revealables.forEach((el) => io.observe(el));
  }

  /* ---------- Año del pie ---------- */
  $("#year").textContent = new Date().getFullYear();
})();
