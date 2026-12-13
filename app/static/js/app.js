document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".rating-options").forEach((group) => {
    const paint = () => {
      const selected = Number(group.querySelector("input:checked")?.value || 0);
      group.querySelectorAll("label").forEach((label) => {
        label.classList.toggle("rating-selected", Number(label.querySelector("input").value) <= selected);
      });
    };
    group.addEventListener("change", paint);
    paint();
  });
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (event) => {
      const note = form.querySelector("textarea[name='note']");
      if (note && !note.value.trim()) {
        event.preventDefault();
        note.focus();
        note.setCustomValidity("Informe a justificativa para o cliente.");
        note.reportValidity();
        note.addEventListener("input", () => note.setCustomValidity(""), { once: true });
        return;
      }
      if (form.dataset.confirm && !window.confirm(form.dataset.confirm)) event.preventDefault();
    });
  });
  document.querySelectorAll(".flash").forEach((flash) => {
    window.setTimeout(() => flash.classList.add("flash-fade"), 5500);
  });
});
