(() => {
  const button = document.querySelector("[data-copy-giving]");
  if (!button) return;

  const status = document.getElementById("copy-giving-status");
  const text = button.dataset.copyGiving || "";

  async function copyText() {
    if (navigator.clipboard && window.isSecureContext) {
      await navigator.clipboard.writeText(text);
      return;
    }

    const temporary = document.createElement("textarea");
    temporary.value = text;
    temporary.setAttribute("readonly", "");
    temporary.style.position = "fixed";
    temporary.style.opacity = "0";
    document.body.appendChild(temporary);
    temporary.select();
    const copied = document.execCommand("copy");
    temporary.remove();
    if (!copied) throw new Error("No se pudo copiar");
  }

  button.addEventListener("click", async () => {
    button.disabled = true;
    try {
      await copyText();
      status.textContent = "Datos copiados";
    } catch (error) {
      status.textContent = "No se pudo copiar. Selecciona los datos y cópialos manualmente.";
    } finally {
      button.disabled = false;
    }
  });
})();
