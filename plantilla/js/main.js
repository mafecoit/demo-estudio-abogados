const header = document.querySelector(".site-header");
const toggle = document.querySelector(".menu-toggle");

function headerState() {
  if (header) header.classList.toggle("scrolled", window.scrollY > 18);
}

function setMenu(open) {
  if (!header || !toggle) return;
  header.classList.toggle("nav-open", open);
  document.body.classList.toggle("menu-lock", open);
  toggle.setAttribute("aria-expanded", String(open));
  toggle.setAttribute("aria-label", open ? "Cerrar menú" : "Abrir menú");
}

headerState();
window.addEventListener("scroll", headerState, { passive: true });

toggle?.addEventListener("click", () => {
  setMenu(!header.classList.contains("nav-open"));
});

document.querySelectorAll(".nav a").forEach((link) => {
  link.addEventListener("click", () => setMenu(false));
});

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && header?.classList.contains("nav-open")) {
    setMenu(false);
    toggle?.focus();
  }
});

document.querySelectorAll(".faq-item").forEach((item, index) => {
  const button = item.querySelector(".faq-question");
  const answer = item.querySelector(".faq-answer");
  if (!button || !answer) return;

  const answerId = answer.id || `faq-answer-${index + 1}`;
  answer.id = answerId;
  button.setAttribute("aria-controls", answerId);
  button.setAttribute("aria-expanded", "false");

  button.addEventListener("click", () => {
    const wasOpen = item.classList.contains("open");

    document.querySelectorAll(".faq-item.open").forEach((openItem) => {
      openItem.classList.remove("open");
      const openButton = openItem.querySelector(".faq-question");
      const openAnswer = openItem.querySelector(".faq-answer");
      openButton?.setAttribute("aria-expanded", "false");
      if (openAnswer) openAnswer.style.maxHeight = "";
    });

    if (!wasOpen) {
      item.classList.add("open");
      button.setAttribute("aria-expanded", "true");
      answer.style.maxHeight = `${answer.scrollHeight}px`;
    }
  });
});

const revealElements = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver(
    (entries) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          entry.target.classList.add("visible");
          observer.unobserve(entry.target);
        }
      });
    },
    { threshold: 0.12 }
  );
  revealElements.forEach((element) => observer.observe(element));
} else {
  revealElements.forEach((element) => element.classList.add("visible"));
}

const form = document.querySelector("[data-contact-form]");
form?.addEventListener("submit", (event) => {
  event.preventDefault();
  const data = new FormData(form);
  const name = (data.get("nombre") || "").toString().trim();
  const phone = (data.get("telefono") || "").toString().trim();
  const area = (data.get("area") || "Consulta legal").toString();
  const message = (data.get("mensaje") || "").toString().trim();

  if (!name || !message) {
    alert("Completa tu nombre y el detalle de tu consulta.");
    return;
  }

  const phoneLine = phone ? `\nTeléfono de contacto: ${phone}.` : "";
  const text = encodeURIComponent(
    `Hola, soy ${name}.${phoneLine}\nÁrea de consulta: ${area}.\n\n${message}`
  );

  // El numero viene de datos.json. Sin numero, WhatsApp deja elegir el contacto.
  const number = form.dataset.whatsapp || "";
  window.open(`https://wa.me/${number}?text=${text}`, "_blank", "noopener");
});
