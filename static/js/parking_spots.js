// Parking Spot Management

document.addEventListener('DOMContentLoaded', function () {

    const garageSelect = document.getElementById('garage-select');
    const floorSelect = document.getElementById('floor-select');
    const parkingTable = document.getElementById('parking-table-container');
    const saveButton = document.getElementById('save-parking-changes');

    Array.from(floorSelect.options).forEach(function (option) {

    if (option.value !== '') {
        option.hidden = true;
    }

});

    garageSelect.addEventListener('change', function () {

    const selectedGarage = this.value;

    floorSelect.value = '';
    floorSelect.disabled = true;

    Array.from(floorSelect.options).forEach(function (option) {

        if (option.value === '') {
            option.hidden = false;
        } else {
            option.hidden = option.dataset.garageId !== selectedGarage;
        }

    });

    if (selectedGarage !== '') {
        floorSelect.disabled = false;
    }

});

    floorSelect.addEventListener('change', function () {

    const selectedFloor = this.value;

    if (selectedFloor !== '') {

        parkingTable.style.display = 'block';

        fetch(`/admin/parking-spots/${selectedFloor}`)
            .then(response => response.json())
            .then(spots => {

                const tableBody = document.getElementById('parking-spots-body');

                tableBody.innerHTML = '';

                spots.forEach(function (spot) {

                    const row = document.createElement('tr');

                    let statusCell;

                    if (spot.status === 'Available' || spot.status === 'Unavailable') {

                        statusCell = `
                            <td>
                                <select class="parking-spot-status" data-spot-id="${spot.id}">
                                    <option value="Available" ${spot.status === 'Available' ? 'selected' : ''}>Available</option>
                                    <option value="Unavailable" ${spot.status === 'Unavailable' ? 'selected' : ''}>Unavailable</option>
                                </select>
                            </td>
                        `;

                    } else {

                        statusCell = `<td>${spot.status}</td>`;

                    }

                    row.innerHTML = `
                    <td>${spot.spot_number}</td>

                    <td>
                        <select class="parking-vehicle-type" data-spot-id="${spot.id}">
                            <option value="Regular Cars" ${spot.vehicle_type === 'Regular Cars' ? 'selected' : ''}>Regular Cars</option>
                            <option value="Motorcycles" ${spot.vehicle_type === 'Motorcycles' ? 'selected' : ''}>Motorcycles</option>
                            <option value="Large Cars" ${spot.vehicle_type === 'Large Cars' ? 'selected' : ''}>Large Cars</option>
                        </select>
                    </td>

                    ${statusCell}


                `;

                    tableBody.appendChild(row);

                });

            })

            .catch(error => {
                console.error('Error loading parking spots:', error);
            });

    } else {
        parkingTable.style.display = 'none';
    }

});


saveButton.addEventListener('click', function () {

    const selectedFloor = floorSelect.value;

    const vehicleTypeSelects = document.querySelectorAll('.parking-vehicle-type');
    const statusSelects = document.querySelectorAll('.parking-spot-status');

    const changes = [];

    vehicleTypeSelects.forEach(function (select) {

        const spotId = select.dataset.spotId;

        changes.push({
            id: spotId,
            vehicle_type: select.value
        });    

});

    statusSelects.forEach(function (select) {

            const spotId = select.dataset.spotId;

            const existingChange = changes.find(change => change.id === spotId);

            if (existingChange) {
                existingChange.status = select.value;
            }

        });

        fetch('/admin/parking-spots/save', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                floor_id: selectedFloor,
                changes: changes
            })
        })

        .then(async response => ({
            ok: response.ok,
            data: await response.json()
        }))
        .then(result => {

            if (!result.ok) {
                alert(result.data.error);
                return;
            }

            alert(result.data.message);
            floorSelect.dispatchEvent(new Event('change'));

        })
        .catch(error => {
            console.error('Error saving parking spots:', error);
            alert('An error occurred while saving changes.');
        });



});


});