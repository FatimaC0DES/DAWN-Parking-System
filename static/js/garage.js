// DAWN Garage Management

document.addEventListener('DOMContentLoaded', function () {
    
    lucide.createIcons();

        // Garage Tab Switching

    const createTab = document.getElementById('create-tab');
    const garagesTab = document.getElementById('garages-tab');

    const createSection = document.getElementById('create-section');
    const garagesSection = document.getElementById('garages-section');

    createTab.addEventListener('click', function () {
        createTab.classList.add('active');
        garagesTab.classList.remove('active');

        createSection.classList.add('active');
        garagesSection.classList.remove('active');
    });

    garagesTab.addEventListener('click', function () {
        garagesTab.classList.add('active');
        createTab.classList.remove('active');

        garagesSection.classList.add('active');
        createSection.classList.remove('active');
    });


    const floorCountInput = document.getElementById('garage_level');
    const floorContainer = document.getElementById('floor-details-container');
    const totalSpotsDisplay = document.getElementById('total-spots');

    function updateTotalSpots() {

        const spotInputs = floorContainer.querySelectorAll('.floor-spots-input');

        let total = 0;

        spotInputs.forEach(function (input) {
            total += parseInt(input.value) || 0;
        });

        totalSpotsDisplay.textContent = total;

    }

    floorCountInput.addEventListener('input', function () {

    const floorCount = parseInt(this.value) || 0;

    floorContainer.innerHTML = '';

    for (let i = 1; i <= floorCount; i++) {

        const floorSection = document.createElement('div');

        floorSection.classList.add('garage-floor-card');

        floorSection.innerHTML = `
            <h4>Floor ${i}</h4>

            <div class="garage-form-group">
                <label>Floor Name</label>
                <input
                    type="text"
                    name="floor_names[]"
                    placeholder="e.g. Ground Floor"
                    required
                >
            </div>

            <div class="garage-form-group">
                <label>Number of Parking Spots</label>
                <input
                    type="number"
                    name="floor_spots[]"
                    placeholder="Enter number of spots"
                    min="1"
                    required
                    class="floor-spots-input"
                >
            </div>
        `;

        floorContainer.appendChild(floorSection);

        

    }

    const spotInputs = floorContainer.querySelectorAll('.floor-spots-input');

        spotInputs.forEach(function (input) {
            input.addEventListener('input', updateTotalSpots);
        });
    updateTotalSpots();

});

    // Garage Dropdown Menus
    const garageMenuButtons = document.querySelectorAll('.garage-menu-button');

    garageMenuButtons.forEach(function (button) {
        button.addEventListener('click', function () {
            const dropdown = button.nextElementSibling;

            dropdown.classList.toggle('show');
        });
    });

    
    // Edit Garage
    const garageEditButtons = document.querySelectorAll('.garage-edit-button');

    garageEditButtons.forEach(function (button) {
        button.addEventListener('click', function () {
            const garageCard = button.closest('.garage-card');
            const floorDetails = garageCard.querySelector('.garage-floor-details');

            button.closest('.garage-dropdown').classList.remove('show');

            floorDetails.classList.toggle('show');
        });
    });


});