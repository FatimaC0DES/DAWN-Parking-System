// DAWN Floating Action Menu

document.addEventListener('DOMContentLoaded', function () {

    const floatingMenu = document.querySelector('.floating-menu');
    const homeButton = document.querySelector('.floating-home-button');

    homeButton.addEventListener('click', function () {

        floatingMenu.classList.toggle('is-open');

    });

});