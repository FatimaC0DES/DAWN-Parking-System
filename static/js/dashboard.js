// DAWN Floating Action Menu

document.addEventListener('DOMContentLoaded', function () {

    const floatingMenu = document.querySelector('.floating-menu');
    const homeButton = document.querySelector('.floating-home-button');

    // Stop if the floating menu does not exist on this page
    if (!floatingMenu || !homeButton) {
        return;
    }

    // Create background overlay
    const menuOverlay = document.createElement('div');
    menuOverlay.classList.add('floating-menu-overlay');

    document.body.appendChild(menuOverlay);

    // Toggle menu
    homeButton.addEventListener('click', function () {

        floatingMenu.classList.toggle('is-open');
        menuOverlay.classList.toggle('is-visible');

    });

    // Close menu when clicking outside
    document.addEventListener('click', function (event) {

        if (
            floatingMenu.classList.contains('is-open') &&
            !floatingMenu.contains(event.target)
        ) {
            floatingMenu.classList.remove('is-open');
            menuOverlay.classList.remove('is-visible');
        }

    });

});