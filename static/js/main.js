document.addEventListener("DOMContentLoaded", () => {

  const studentForms = document.querySelectorAll("#studentForm");
  studentForms.forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (!form.checkValidity()) {
        e.preventDefault();
        e.stopPropagation();
      }
      form.classList.add("was-validated");
    });
  });

  const deleteForms = document.querySelectorAll(".delete-form");
  deleteForms.forEach((form) => {
    form.addEventListener("submit", (e) => {
      const confirmed = window.confirm(
        "Are you sure you want to delete this student?\nThis action cannot be undone."
      );
      if (!confirmed) e.preventDefault();
    });
  });

  const alerts = document.querySelectorAll(".alert");
  alerts.forEach((alertEl) => {
    setTimeout(() => {
      alertEl.style.transition = "opacity 0.4s ease";
      alertEl.style.opacity = "0";
      setTimeout(() => alertEl.remove(), 400);
    }, 4500);
  });

  const clickableRows = document.querySelectorAll("tr[data-href]");
  clickableRows.forEach((row) => {
    row.style.cursor = "pointer";
    row.addEventListener("click", (e) => {
      if (e.target.closest("a, button, form")) return;
      window.location.href = row.dataset.href;
    });
  });

  const searchInput = document.querySelector("input[name='q']");
  if (searchInput) {
    searchInput.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        searchInput.value = "";
        searchInput.blur();
      }
    });
  }

  const countEls = document.querySelectorAll(".count-up");
  countEls.forEach((el) => {
    const target = parseInt(el.textContent, 10);
    if (isNaN(target) || target === 0) return;
    let current = 0;
    const stepTime = Math.max(20, 800 / target);
    const timer = setInterval(() => {
      current++;
      el.textContent = current;
      if (current >= target) {
        clearInterval(timer);
        el.textContent = target;
      }
    }, stepTime);
  });

});
