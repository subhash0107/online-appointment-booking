document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".btn").forEach((button) => {
    button.addEventListener("mousedown", () => button.classList.add("active"));
  });
});
