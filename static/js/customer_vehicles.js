// Customer Vehicles Page

document.addEventListener('DOMContentLoaded', function () {

    const menuButtons = document.querySelectorAll('.vehicle-menu-button');

    const deleteButtons = document.querySelectorAll('.delete-vehicle-button');

    const deleteModal = document.getElementById('delete-vehicle-modal');

    const cancelDeleteButton = document.querySelector('.cancel-delete-button');

    const confirmDeleteButton = document.querySelector('.confirm-delete-button');

    let selectedVehicleId = null;


    // Open and close vehicle dropdown menus

    menuButtons.forEach(function (button) {

        button.addEventListener('click', function (event) {

            event.stopPropagation();

            const dropdown = button.nextElementSibling;

            document.querySelectorAll('.vehicle-dropdown-menu').forEach(function (menu) {
                if (menu !== dropdown) {
                    menu.classList.remove('show');
                }
            });

            dropdown.classList.toggle('show');

        });

    });


    // Close dropdown when clicking outside

    document.addEventListener('click', function () {

        document.querySelectorAll('.vehicle-dropdown-menu').forEach(function (menu) {
            menu.classList.remove('show');
        });

    });


    // Open confirmation modal

    deleteButtons.forEach(function (button) {

        button.addEventListener('click', function (event) {

            event.stopPropagation();

            selectedVehicleId = button.dataset.vehicleId;

            deleteModal.classList.add('show');

            button.closest('.vehicle-dropdown-menu').classList.remove('show');

        });

    });


    // Cancel deletion

    cancelDeleteButton.addEventListener('click', function () {

        deleteModal.classList.remove('show');

        selectedVehicleId = null;

    });

        // Confirm vehicle deletion

    confirmDeleteButton.addEventListener('click', async function () {

        if (!selectedVehicleId) {
            return;
        }

        try {

            const response = await fetch(
                `/customer/vehicles/${selectedVehicleId}/delete`,
                {
                    method: 'POST'
                }
            );

            const data = await response.json();

            if (!response.ok) {
                alert(data.error || 'Unable to remove vehicle.');
                return;
            }

            deleteModal.classList.remove('show');

            window.location.reload();

        } catch (error) {

            alert('An error occurred while removing the vehicle.');

        }

    });


});

