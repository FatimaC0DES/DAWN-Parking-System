// Reservation Dropdown Menu

document.querySelectorAll('.reservation-menu-button').forEach(button => {
    button.addEventListener('click', function (event) {
        event.stopPropagation();

        const menu = this.nextElementSibling;

        document.querySelectorAll('.reservation-dropdown-menu').forEach(otherMenu => {
            if (otherMenu !== menu) {
                otherMenu.classList.remove('show');
            }
        });

        menu.classList.toggle('show');
    });
});

document.addEventListener('click', function () {
    document.querySelectorAll('.reservation-dropdown-menu').forEach(menu => {
        menu.classList.remove('show');
    });
});

