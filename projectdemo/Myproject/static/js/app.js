const toggleButton = document.querySelector("[data-menu-toggle]");
const menu = document.querySelector("[data-menu]");

if (toggleButton && menu) {
    toggleButton.addEventListener("click", () => {
        menu.classList.toggle("open");
    });
}
