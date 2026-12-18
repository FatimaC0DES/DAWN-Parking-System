// Customer Booking Page

document.addEventListener('DOMContentLoaded', function () {

        // Reservation Period

    const startTime = document.getElementById('start-time');
    const endTime = document.getElementById('end-time');

    // Prevent selecting a past date or time
    function updateStartMinimum() {

        const now = new Date();

        now.setMinutes(now.getMinutes() - now.getTimezoneOffset());

        startTime.min = now.toISOString().slice(0, 16);

        endTime.min = startTime.value || startTime.min;

    }

    updateStartMinimum();

    // End time must be after start time
    startTime.addEventListener('change', function () {

        endTime.min = startTime.value;

        if (endTime.value && endTime.value < startTime.value) {
            endTime.value = '';
        }

    });

        endTime.addEventListener('change', function () {

        if (endTime.value && endTime.value <= startTime.value) {
            alert('End date and time must be later than the start date and time.');
            endTime.value = '';
        }

    });

    const garageSelect = document.getElementById('garage');
    const floorSelect = document.getElementById('floor');

    const vehicleSelect = document.getElementById('vehicle');

    // Booking Summary Modal

    const proceedButton = document.getElementById('proceed-booking');


    const summaryModal = document.getElementById('booking-summary-modal');
    const summaryDetails = document.getElementById('booking-summary-details');


    const confirmationModal = document.getElementById('booking-confirmation-modal');
    const closeConfirmationButton = document.getElementById('close-confirmation-modal');

    const printTicketButton = document.getElementById('print-ticket');
    const parkingTicketDetails = document.getElementById('parking-ticket-details');
    
    const ticketReference = document.getElementById('ticket-reference');

    let reservationCreatedAt = '';


    const dashboardUrl = confirmationModal.dataset.dashboardUrl;

    // Return to Customer Dashboard when X is clicked
    closeConfirmationButton.addEventListener('click', function () {
        window.location.href = dashboardUrl;
    });

    const closeSummaryButton = document.getElementById('close-summary-modal');
    const backToBookingButton = document.getElementById('back-to-booking');

    const confirmBookingButton = document.getElementById('confirm-booking');


    const paymentTypeSelect = document.getElementById('payment-type');

    // Format reservation date and time
    function formatDateTime(value) {

        const date = new Date(value);

        return date.toLocaleString('en-GB', {
            day: '2-digit',
            month: 'long',
            year: 'numeric',
            hour: '2-digit',
            minute: '2-digit'
        });

    }


    // Display booking details in the summary modal
    function displayBookingSummary() {

        const garageName = garageSelect.options[garageSelect.selectedIndex].text;
        const floorName = floorSelect.options[floorSelect.selectedIndex].text;
        const vehicleDetails = vehicleSelect.options[vehicleSelect.selectedIndex].text;
        const parkingSpot = document.getElementById('parking-spot').value;
        const paymentType = paymentTypeSelect.value;

        const vehicleType = vehicleSelect.options[vehicleSelect.selectedIndex].dataset.vehicleType;

        const hourlyRate = {
            'Motorcycle': 50,
            'Regular Car': 100,
            'Large Car': 150
        };

        const duration = new Date(endTime.value) - new Date(startTime.value);
        const days = Math.ceil(duration / (1000 * 60 * 60 * 24));
        const parkingFee = hourlyRate[vehicleType] * days;


        const details = [
            ['Garage', garageName],
            ['Floor', floorName],
            ['Vehicle', vehicleDetails],
            ['Parking Spot', parkingSpot],
            ['Start Date & Time', formatDateTime(startTime.value)],
            ['End Date & Time', formatDateTime(endTime.value)],
            ['Parking Fee', `₦${parkingFee.toLocaleString('en-NG')}`],
            ['Payment Type', paymentType]
        ];

        summaryDetails.innerHTML = '';

        details.forEach(function (detail) {

            const row = document.createElement('div');
            row.className = 'booking-summary-row';

            const label = document.createElement('span');
            label.textContent = detail[0];

            const value = document.createElement('strong');
            value.textContent = detail[1];

            row.appendChild(label);
            row.appendChild(value);

            summaryDetails.appendChild(row);

        });

    }


    // Display reservation details on the printable ticket
    function displayParkingTicket() {

        const garageName = garageSelect.options[garageSelect.selectedIndex].text;
        const floorName = floorSelect.options[floorSelect.selectedIndex].text;
        const vehicleDetails = vehicleSelect.options[vehicleSelect.selectedIndex].text;
        const parkingSpot = document.getElementById('parking-spot').value;
        const paymentType = paymentTypeSelect.value;

        const vehicleType = vehicleSelect.options[vehicleSelect.selectedIndex].dataset.vehicleType;

        const hourlyRate = {
            'Motorcycle': 50,
            'Regular Car': 100,
            'Large Car': 150
        };

        const duration = new Date(endTime.value) - new Date(startTime.value);
        const days = Math.ceil(duration / (1000 * 60 * 60 * 24));
        const parkingFee = hourlyRate[vehicleType] * days;

        const details = [
            ['Ticket Reference', ticketReference.textContent.trim()],
            ['Reservation Created', reservationCreatedAt],
            ['Garage', garageName],
            ['Floor', floorName],
            ['Vehicle', vehicleDetails],
            ['Parking Spot', parkingSpot],
            ['Start Date & Time', formatDateTime(startTime.value)],
            ['End Date & Time', formatDateTime(endTime.value)],
            ['Parking Fee', `₦${parkingFee.toLocaleString('en-NG')}`],
            ['Payment Type', paymentType]
        ];

        parkingTicketDetails.innerHTML = '';

        details.forEach(function (detail, index) {

            const row = document.createElement('div');

            row.className = 'parking-ticket-row';

            if (index === 0) {
                row.classList.add('parking-ticket-reference');
            }

            const label = document.createElement('span');
            label.textContent = detail[0];

            const value = document.createElement('strong');
            value.textContent = detail[1];

            row.appendChild(label);
            row.appendChild(value);

            parkingTicketDetails.appendChild(row);

        });

    }


    // Open booking summary when Proceed is clicked
    proceedButton.addEventListener('click', function () {

        displayBookingSummary();

        summaryModal.style.display = 'flex';

    });

    // Close booking summary using X button
    closeSummaryButton.addEventListener('click', function () {

        summaryModal.style.display = 'none';

    });

    // Return to booking form using Back button
    backToBookingButton.addEventListener('click', function () {

        summaryModal.style.display = 'none';

    });

    
    // Save booking and open confirmation modal
    confirmBookingButton.addEventListener('click', async function () {

        confirmBookingButton.disabled = true;
        confirmBookingButton.textContent = 'Processing...';

        try {

            const response = await fetch('/customer/booking/confirm', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    garage_id: garageSelect.value,
                    floor_id: floorSelect.value,
                    vehicle_id: vehicleSelect.value,
                    spot_id: document.getElementById('selected-spot-id').value,
                    start_time: startTime.value,
                    end_time: endTime.value,
                    payment_type: paymentTypeSelect.value
                })
            });

            const result = await response.json();

            if (!response.ok) {
                throw new Error(result.error || 'Unable to create reservation.');
            }

            ticketReference.textContent = result.ticket_reference;

            reservationCreatedAt = result.created_at;

            summaryModal.style.display = 'none';

            confirmationModal.classList.remove('show-animation');
            confirmationModal.style.display = 'flex';

            void confirmationModal.offsetWidth;

            confirmationModal.classList.add('show-animation');

            displayParkingTicket();

        } catch (error) {

            alert(error.message);

        } finally {

            confirmBookingButton.disabled = false;
            confirmBookingButton.textContent = 'Confirm Booking';

        }

    });

    // Print parking ticket
    printTicketButton.addEventListener('click', function () {

        window.print();

    });


    const spotModal = document.getElementById('parking-spot-modal');
    const chooseSpotButton = document.getElementById('choose-spot-button');
    const availableSpotsList = document.getElementById('available-spots-list');

    const closeSpotButton = document.getElementById('close-spot-modal');

    // Open parking spot modal
    chooseSpotButton.addEventListener('click', async function () {

        spotModal.style.display = 'flex';

        availableSpotsList.innerHTML = '<p>Loading available spots...</p>';

        try {

            const floorId = floorSelect.value;
            const vehicleId = vehicleSelect.value;

            const response = await fetch(
                `/customer/booking/spots/${floorId}?vehicle_id=${vehicleId}&start_time=${encodeURIComponent(startTime.value)}&end_time=${encodeURIComponent(endTime.value)}`
            );

            if (!response.ok) {
                throw new Error('Failed to load parking spots.');
            }

            const spots = await response.json();

            if (spots.length === 0) {

                availableSpotsList.innerHTML = `
                    <div class="no-available-spots">
                        <i data-lucide="frown"></i>
                        <p>Sorry, there are no available parking spots on this floor for your vehicle at this time.</p>
                    </div>
                `;

                lucide.createIcons();

                return;
            }

            availableSpotsList.innerHTML = '';

            spots.forEach(function (spot) {

                const spotItem = document.createElement('div');
                spotItem.className = 'available-spot-item';

                spotItem.innerHTML = `
                    <span>Spot ${spot.spot_number}</span>
                    <button type="button">Book</button>
                `;

                const bookButton = spotItem.querySelector('button');

                bookButton.addEventListener('click', function () {

                    document.getElementById('parking-spot').value = spot.spot_number;
                    document.getElementById('selected-spot-id').value = spot.id;

                    spotModal.style.display = 'none';

                    updateProceedButton();

                });

                availableSpotsList.appendChild(spotItem);

            });

        } catch (error) {

            console.error('Error loading parking spots:', error);

            availableSpotsList.innerHTML =
                '<p>Unable to load available parking spots. Please try again.</p>';

        }

    });

    // Close parking spot modal
    closeSpotButton.addEventListener('click', function () {
        spotModal.style.display = 'none';
    });

    // Enable spot selection when floor and vehicle and start and end time are selected
    function updateSpotButton() {
    chooseSpotButton.disabled = !(
        garageSelect.value &&
        floorSelect.value &&
        vehicleSelect.value &&
        vehicleSelect.value !== 'new' &&
        startTime.value &&
        endTime.value &&
        endTime.value > startTime.value
    );
}


        // Enable Proceed button when all booking details are completed

    function updateProceedButton() {

        proceedButton.disabled = !(
            garageSelect.value &&
            floorSelect.value &&
            vehicleSelect.value &&
            vehicleSelect.value !== 'new' &&
            startTime.value &&
            endTime.value &&
            endTime.value > startTime.value &&
            document.getElementById('selected-spot-id').value &&
            paymentTypeSelect.value
        );

    }

    updateProceedButton();



        // Update spot selection when reservation period changes
    startTime.addEventListener('change', function () {

        document.getElementById('parking-spot').value = '';
        document.getElementById('selected-spot-id').value = '';

        updateSpotButton();

        updateProceedButton();

    });

    endTime.addEventListener('change', function () {

        document.getElementById('parking-spot').value = '';
        document.getElementById('selected-spot-id').value = '';

        updateSpotButton();

        updateProceedButton();

    });


    floorSelect.addEventListener('change', function () {

    document.getElementById('parking-spot').value = '';
    document.getElementById('selected-spot-id').value = '';

    updateSpotButton();

    updateProceedButton();

});

    vehicleSelect.addEventListener('change', function () {

    document.getElementById('parking-spot').value = '';
    document.getElementById('selected-spot-id').value = '';

    updateSpotButton();

    updateProceedButton();

});

    vehicleSelect.addEventListener('change', function () {

    if (vehicleSelect.value === 'new') {
        window.location.href = vehicleSelect.dataset.addUrl;
    }

});


    paymentTypeSelect.addEventListener('change', function () {
    updateProceedButton();
});




    // Load floors when a garage is selected
    garageSelect.addEventListener('change', async function () {

        const garageId = garageSelect.value;

        floorSelect.innerHTML = '<option value="">Choose a floor</option>';
        floorSelect.disabled = true;

        vehicleSelect.disabled = true;
        document.getElementById('parking-spot').value = '';
        document.getElementById('selected-spot-id').value = '';
        chooseSpotButton.disabled = true;

        updateProceedButton();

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
            vehicleSelect.disabled = false;

        } catch (error) {

            console.error('Error loading floors:', error);

        }

    });

});

