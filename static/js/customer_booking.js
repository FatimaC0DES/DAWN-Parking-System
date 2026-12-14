// Customer Booking Page

document.addEventListener('DOMContentLoaded', function () {

    const garageSelect = document.getElementById('garage');
    const floorSelect = document.getElementById('floor');


    // Load floors when a garage is selected
    garageSelect.addEventListener('change', async function () {

        const garageId = garageSelect.value;

        floorSelect.innerHTML = '<option value="">Choose a floor</option>';
        floorSelect.disabled = true;

        if (!garageId) {
            return;
        }

        try {

            const response = await fetch(`/customer/booking/floors/${garageId}`);

            const floors = await response.json();

            floors.forEach(function (floor) {

                const option = document.createElement('option');

                option.value = floor.floor_id;
                option.textContent = floor.floor_name;

                floorSelect.appendChild(option);

            });

            floorSelect.disabled = floors.length === 0;

        } catch (error) {

            console.error('Error loading floors:', error);

        }

    });

});

