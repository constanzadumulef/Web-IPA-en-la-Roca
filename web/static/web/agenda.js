(() => {
  const grid = document.getElementById("calendar-grid");
  const list = document.getElementById("agenda-event-list");
  if (!grid || !list) return;

  const monthLabel = document.getElementById("calendar-month");
  const previousButton = document.getElementById("calendar-prev");
  const nextButton = document.getElementById("calendar-next");
  const listTitle = document.getElementById("agenda-list-title");
  const upcomingButton = document.getElementById("agenda-show-upcoming");
  const emptyMessage = list.querySelector(".agenda-empty");
  const eventItems = [...list.querySelectorAll(".agenda-event-item")];
  const events = eventItems.map((element) => ({
    element,
    date: element.dataset.agendaDate,
    title: element.dataset.agendaTitle,
  }));
  const eventsByDate = new Map();
  events.forEach((event) => {
    const items = eventsByDate.get(event.date) || [];
    items.push(event);
    eventsByDate.set(event.date, items);
  });

  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const todayKey = toKey(today);
  const todayMonth = new Date(today.getFullYear(), today.getMonth(), 1);
  const firstUpcoming = events.find((event) => event.date >= todayKey);
  const requestedDate = new URLSearchParams(window.location.search).get("fecha");
  const validRequestedDate = requestedDate && /^\d{4}-\d{2}-\d{2}$/.test(requestedDate)
    && !Number.isNaN(parseKey(requestedDate).getTime()) && toKey(parseKey(requestedDate)) === requestedDate
    ? requestedDate : null;
  const initialDate = validRequestedDate || (firstUpcoming ? firstUpcoming.date : null);
  let month = initialDate ? startOfMonth(parseKey(initialDate)) : todayMonth;
  let selectedDate = initialDate;
  let filter = validRequestedDate ? { type: "date", value: validRequestedDate } : { type: "upcoming" };
  let dynamicEmpty = null;

  function toKey(date) {
    return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
  }

  function parseKey(value) {
    const [year, monthNumber, day] = value.split("-").map(Number);
    return new Date(year, monthNumber - 1, day);
  }

  function startOfMonth(date) {
    return new Date(date.getFullYear(), date.getMonth(), 1);
  }

  function sameMonth(left, right) {
    return left.getFullYear() === right.getFullYear() && left.getMonth() === right.getMonth();
  }

  function dateLabel(value) {
    return parseKey(value).toLocaleDateString("es-CL", { day: "numeric", month: "long", year: "numeric" });
  }

  function renderCalendar() {
    monthLabel.textContent = month.toLocaleDateString("es-CL", { month: "long", year: "numeric" });
    previousButton.disabled = month <= todayMonth;
    grid.replaceChildren();

    const offset = (new Date(month.getFullYear(), month.getMonth(), 1).getDay() + 6) % 7;
    for (let i = 0; i < offset; i += 1) {
      const blank = document.createElement("span");
      blank.className = "calendar-blank";
      blank.setAttribute("aria-hidden", "true");
      grid.append(blank);
    }

    const daysInMonth = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate();
    for (let day = 1; day <= daysInMonth; day += 1) {
      const date = new Date(month.getFullYear(), month.getMonth(), day);
      const key = toKey(date);
      const dayEvents = eventsByDate.get(key) || [];
      const button = document.createElement("button");
      button.type = "button";
      button.className = "calendar-day";
      button.textContent = String(day);
      button.setAttribute("aria-label", dayEvents.length
        ? `${dateLabel(key)}, ${dayEvents.length} ${dayEvents.length === 1 ? "actividad" : "actividades"}`
        : dateLabel(key));
      if (key === todayKey) button.classList.add("is-today");
      if (key === selectedDate) button.classList.add("is-selected");
      if (dayEvents.length) button.classList.add("has-events");
      button.addEventListener("click", () => {
        selectedDate = key;
        filter = { type: "date", value: key };
        renderCalendar();
        renderList();
      });
      grid.append(button);
    }
  }

  function renderList() {
    let matchingEvents;
    if (filter.type === "date") {
      matchingEvents = events.filter((event) => event.date === filter.value);
      listTitle.textContent = `Actividades · ${dateLabel(filter.value)}`;
      upcomingButton.hidden = false;
    } else if (filter.type === "month") {
      matchingEvents = events.filter((event) => sameMonth(parseKey(event.date), month));
      listTitle.textContent = `Actividades · ${month.toLocaleDateString("es-CL", { month: "long", year: "numeric" })}`;
      upcomingButton.hidden = false;
    } else {
      matchingEvents = events;
      listTitle.textContent = "Próximas actividades";
      upcomingButton.hidden = true;
    }

    eventItems.forEach((item) => {
      item.hidden = !matchingEvents.some((event) => event.element === item);
    });
    if (emptyMessage) emptyMessage.hidden = events.length > 0;
    if (!dynamicEmpty) {
      dynamicEmpty = document.createElement("p");
      dynamicEmpty.className = "agenda-empty agenda-empty-dynamic";
      list.append(dynamicEmpty);
    }
    dynamicEmpty.textContent = filter.type === "date"
      ? "No hay actividades publicadas para este día."
      : "No hay actividades publicadas para este mes.";
    dynamicEmpty.hidden = filter.type === "upcoming" || matchingEvents.length > 0;
  }

  previousButton.addEventListener("click", () => {
    month = new Date(month.getFullYear(), month.getMonth() - 1, 1);
    selectedDate = null;
    filter = { type: "month" };
    renderCalendar();
    renderList();
  });
  nextButton.addEventListener("click", () => {
    month = new Date(month.getFullYear(), month.getMonth() + 1, 1);
    selectedDate = null;
    filter = { type: "month" };
    renderCalendar();
    renderList();
  });
  upcomingButton.addEventListener("click", () => {
    if (firstUpcoming) {
      month = startOfMonth(parseKey(firstUpcoming.date));
      selectedDate = firstUpcoming.date;
    }
    filter = { type: "upcoming" };
    renderCalendar();
    renderList();
  });
  eventItems.forEach((item) => {
    item.querySelector(".agenda-event-select")?.addEventListener("click", () => {
      const key = item.dataset.agendaDate;
      month = startOfMonth(parseKey(key));
      selectedDate = key;
      filter = { type: "date", value: key };
      renderCalendar();
      renderList();
    });
  });

  renderCalendar();
  renderList();
})();
