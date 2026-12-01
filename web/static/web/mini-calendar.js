(() => {
  const widget = document.querySelector(".mini-calendar");
  if (!widget) return;
  const grid = widget.querySelector("[data-mini-grid]");
  const label = widget.querySelector("[data-mini-month]");
  const events = new Set((widget.dataset.eventDates || "").split(",").filter(Boolean));
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const monthFloor = new Date(today.getFullYear(), today.getMonth(), 1);
  let month = new Date(monthFloor);
  const key = (date) => `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
  const render = () => {
    label.textContent = month.toLocaleDateString("es-CL", { month: "long", year: "numeric" });
    widget.querySelector("[data-mini-prev]").disabled = month <= monthFloor;
    grid.replaceChildren();
    const offset = (new Date(month.getFullYear(), month.getMonth(), 1).getDay() + 6) % 7;
    for (let i = 0; i < offset; i += 1) {
      const blank = document.createElement("span");
      blank.className = "calendar-blank";
      blank.setAttribute("aria-hidden", "true");
      grid.append(blank);
    }
    const count = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate();
    for (let day = 1; day <= count; day += 1) {
      const date = new Date(month.getFullYear(), month.getMonth(), day);
      const dateKey = key(date);
      const link = document.createElement("a");
      link.className = "calendar-day mini-calendar-day";
      link.textContent = String(day);
      link.href = `${widget.dataset.calendarUrl}?fecha=${dateKey}`;
      link.setAttribute("aria-label", `${date.toLocaleDateString("es-CL", { day: "numeric", month: "long", year: "numeric" })}${events.has(dateKey) ? ", con actividad" : ""}`);
      if (dateKey === key(today)) link.classList.add("is-today");
      if (events.has(dateKey)) link.classList.add("has-events");
      grid.append(link);
    }
  };
  widget.querySelector("[data-mini-prev]").addEventListener("click", () => { month = new Date(month.getFullYear(), month.getMonth() - 1, 1); render(); });
  widget.querySelector("[data-mini-next]").addEventListener("click", () => { month = new Date(month.getFullYear(), month.getMonth() + 1, 1); render(); });
  render();
})();
