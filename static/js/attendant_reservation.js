
document.addEventListener('DOMContentLoaded', function () {

    const customerSelect = document.getElementById('customer_id');
    const vehicleSelect = document.getElementById('vehicle_id');

    const garageSelect = document.getElementById('garage_id');
    const floorSelect = document.getElementById('floor_id');

    const startTime = document.getElementById('start');
    const endTime = document.getElementById('end');

    const customerTypeSelect = document.getElementById('customer_type');

 

    const walkInVehicleType = document.getElementById('vehicle_type');

    const chooseSpotButton = document.getElementById('choose-spot-button');
    const selectedSpotInput = document.getElementById('selected-spot-id');
    const selectedSpotDisplay = document.getElementById('parking-spot');

    const spotModal = document.getElementById('parking-spot-modal');
    const closeSpotModalButton = document.getElementById('close-spot-modal');

    const availableSpotsList = document.getElementById('available-spots-list');

    const paymentMethodSelect = document.getElementById('payment_method');
    const paymentTypeSelect = document.getElementById('payment_type');

    const proceedButton = document.getElementById('proceed-reservation');

    const walkInName = document.getElementById('walk_in_name');
    const walkInPhone = document.getElementById('walk_in_phone');
    const vehicleLicense = document.getElementById('vehicle_license');


        // Reservation Summary and Confirmation

    const summaryModal = document.getElementById('booking-summary-modal');
    const summaryDetails = document.getElementById('booking-summary-details');

    const closeSummaryButton = document.getElementById('close-summary-modal');
    const backToBookingButton = document.getElementById('back-to-booking');
    const confirmBookingButton = document.getElementById('confirm-booking');

    const confirmationModal = document.getElementById('booking-confirmation-modal');
    const closeConfirmationButton = document.getElementById('close-confirmation-modal');

    const ticketReference = document.getElementById('ticket-reference');
    const printTicketButton = document.getElementById('print-ticket');
    const parkingTicketDetails = document.getElementById('parking-ticket-details');

    let parkingFee = 0;
    let reservationCreatedAt = '';

    const dashboardUrl = confirmationModal.dataset.dashboardUrl;

        function formatDateTime(value) {
            return new Date(value).toLocaleString('en-GB', {
                day: '2-digit',
                month: 'long',
                year: 'numeric',
                hour: '2-digit',
                minute: '2-digit'
            });
        }

        function calculateParkingFee() {

            const vehicleType = getSelectedVehicleType();

            const dailyRates = {
                'Motorcycle': 50,
                'Regular Car': 100,
                'Large Car': 150
            };

            const duration = new Date(endTime.value) - new Date(startTime.value);
            const days = Math.ceil(duration / (1000 * 60 * 60 * 24));

            parkingFee = dailyRates[vehicleType] * days;

            return parkingFee;
        }

            function displayReservationSummary() {

                const customerType = customerTypeSelect.value;

                let customerName = '';
                let vehicleDetails = '';

                if (customerType === 'registered') {
                    customerName = customerSelect.options[customerSelect.selectedIndex].text;
                    vehicleDetails = vehicleSelect.options[vehicleSelect.selectedIndex].text;
                } else {
                    customerName = walkInName.value;
                    vehicleDetails = `${vehicleLicense.value} (${walkInVehicleType.value})`;
                }

                const garageName = garageSelect.options[garageSelect.selectedIndex].text;
                const floorName = floorSelect.options[floorSelect.selectedIndex].text;

                const summaryRows = [
                    ['Customer', customerName],
                    ['Vehicle', vehicleDetails],
                    ['Garage', garageName],
                    ['Floor', floorName],
                    ['Parking Spot', selectedSpotDisplay.value],
                    ['Start Date & Time', formatDateTime(startTime.value)],
                    ['End Date & Time', formatDateTime(endTime.value)],
                    ['Parking Fee', `₦${Number(parkingFee).toLocaleString('en-NG', { minimumFractionDigits: 2 })}`],
                    ['Payment Method', paymentMethodSelect.value],
                    ['Payment Type', paymentTypeSelect.value]
                ];

                summaryDetails.innerHTML = '';

                summaryRows.forEach(([label, value]) => {

                    const row = document.createElement('div');
                    row.classList.add('booking-summary-row');

                    row.innerHTML = `
                        <span>${label}</span>
                        <strong></strong>
                    `;

                    row.querySelector('strong').textContent = value;

                    summaryDetails.appendChild(row);

                });

            }


            function displayParkingTicket() {

                const ticketRows = [
                    ['Ticket Reference', ticketReference.textContent],
                    ['Reservation Created', reservationCreatedAt],
                    ['Customer', customerTypeSelect.value === 'registered'
                        ? customerSelect.options[customerSelect.selectedIndex].text
                        : walkInName.value],
                    ['Vehicle', customerTypeSelect.value === 'registered'
                        ? vehicleSelect.options[vehicleSelect.selectedIndex].text
                        : `${vehicleLicense.value} (${walkInVehicleType.value})`],
                    ['Parking Spot', selectedSpotDisplay.value],
                    ['Start Date & Time', formatDateTime(startTime.value)],
                    ['End Date & Time', formatDateTime(endTime.value)],
                    ['Parking Fee', `₦${Number(parkingFee).toLocaleString('en-NG', { minimumFractionDigits: 2 })}`],
                    ['Payment Method', paymentMethodSelect.value],
                    ['Payment Type', paymentTypeSelect.value]
                ];

                parkingTicketDetails.innerHTML = '';

                ticketRows.forEach(([label, value]) => {

                    const row = document.createElement('div');
                    row.classList.add('parking-ticket-row');

                    row.innerHTML = `
                        <span>${label}</span>
                        <strong></strong>
                    `;

                    row.querySelector('strong').textContent = value;

                    parkingTicketDetails.appendChild(row);

                });

            }



        

        

        



    function updateProceedButton() {

        let customerDetailsComplete = false;
        let vehicleDetailsComplete = false;

        if (customerTypeSelect.value === 'registered') {
            customerDetailsComplete = !!customerSelect.value;
            vehicleDetailsComplete = !!vehicleSelect.value;
        }

        if (customerTypeSelect.value === 'walk_in') {
            customerDetailsComplete =
                walkInName.value.trim() !== '' &&
                walkInPhone.value.trim() !== '';

            vehicleDetailsComplete =
                vehicleLicense.value.trim() !== '' &&
                !!walkInVehicleType.value;
        }

        const parkingDetailsComplete =
            !!garageSelect.value &&
            !!floorSelect.value &&
            !!selectedSpotInput.value;

        const reservationPeriodComplete =
            !!startTime.value &&
            !!endTime.value &&
            endTime.value > startTime.value;

        const paymentDetailsComplete =
            !!paymentMethodSelect.value &&
            !!paymentTypeSelect.value;

        proceedButton.disabled = !(
            customerDetailsComplete &&
            vehicleDetailsComplete &&
            parkingDetailsComplete &&
            reservationPeriodComplete &&
            paymentDetailsComplete
        );

    }

    const paymentTypeOptions = Array.from(paymentTypeSelect.options);

    function updatePaymentTypes() {

        const paymentMethod = paymentMethodSelect.value;

        paymentTypeSelect.innerHTML = '';

        const placeholder = document.createElement('option');
        placeholder.value = '';
        placeholder.textContent = 'Select Payment Type';
        paymentTypeSelect.appendChild(placeholder);

        paymentTypeOptions.forEach(option => {

            if (option.value === '') return;

            if (
                (paymentMethod === 'Online' &&
                    ['Card', 'Bank Transfer'].includes(option.value)) ||

                (paymentMethod === 'At Parking Lot' &&
                    ['Card','Cash', 'POS', 'Bank Transfer'].includes(option.value))
            ) {
                paymentTypeSelect.appendChild(option.cloneNode(true));
            }

        });

        paymentTypeSelect.value = '';
        paymentTypeSelect.disabled = !paymentMethod;

    }

    paymentMethodSelect.addEventListener('change', function () {
        updatePaymentTypes();
        updateProceedButton();
    });

paymentTypeSelect.addEventListener('change', updateProceedButton);

walkInName.addEventListener('input', updateProceedButton);
walkInPhone.addEventListener('input', updateProceedButton);
vehicleLicense.addEventListener('input', updateProceedButton);

    updatePaymentTypes();
    updateProceedButton();

    chooseSpotButton.addEventListener('click', function () {

        spotModal.style.display = 'flex';

        availableSpotsList.innerHTML = '<p>Loading available parking spots...</p>';

        const vehicleType = getSelectedVehicleType();
        const floorId = floorSelect.value;
        const start = startTime.value;
        const end = endTime.value;

        const url = `/attendant/reservation/spots/${floorId}?vehicle_type=${encodeURIComponent(vehicleType)}&start_time=${encodeURIComponent(start)}&end_time=${encodeURIComponent(end)}`;


        fetch(url)
            .then(response => {
                if (!response.ok) {
                    throw new Error('Unable to load available parking spots.');
                }

                return response.json();
            })

            .then(spots => {

                availableSpotsList.innerHTML = '';

                if (spots.length === 0) {
                    availableSpotsList.textContent = 'No available parking spots for the selected period.';
                    return;
                }

                spots.forEach(spot => {

                    const spotItem = document.createElement('div');
                    spotItem.classList.add('available-spot-item');

                    const spotNumber = document.createElement('span');
                    spotNumber.textContent = spot.spot_number;

                    const spotButton = document.createElement('button');
                    spotButton.type = 'button';
                    spotButton.textContent = 'Select';

                    spotButton.addEventListener('click', function () {

                        selectedSpotInput.value = spot.id;
                        selectedSpotDisplay.value = spot.spot_number;

                        spotModal.style.display = 'none';

                        updateProceedButton();

                    });

                    spotItem.appendChild(spotNumber);
                    spotItem.appendChild(spotButton);

                    availableSpotsList.appendChild(spotItem);

                });



            })

            .catch(error => {
                console.error(error);
                availableSpotsList.innerHTML = '<p>Unable to load parking spots. Please try again.</p>';
            });








    });


    closeSpotModalButton.addEventListener('click', function () {
        spotModal.style.display = 'none';
    });

    function getSelectedVehicleType() {

        if (customerTypeSelect.value === 'registered') {

            const selectedVehicle = vehicleSelect.options[vehicleSelect.selectedIndex];

            if (!selectedVehicle || !vehicleSelect.value) {
                return '';
            }

            return selectedVehicle.textContent.match(/\((.*?)\)/)?.[1] || '';

        }

        if (customerTypeSelect.value === 'walk_in') {
            return walkInVehicleType.value;
        }

        return '';

    }

    function updateChooseSpotButton() {

        const vehicleType = getSelectedVehicleType();

        const isReady =
            garageSelect.value &&
            floorSelect.value &&
            vehicleType &&
            startTime.value &&
            endTime.value &&
            endTime.value > startTime.value;

        chooseSpotButton.disabled = !isReady;

    }

    customerTypeSelect.addEventListener('change', function () {

    selectedSpotInput.value = '';
    selectedSpotDisplay.value = '';

    updateChooseSpotButton();
    updateProceedButton();

});

    vehicleSelect.addEventListener('change', function () {

        selectedSpotInput.value = '';
        selectedSpotDisplay.value = '';

        updateChooseSpotButton();
        updateProceedButton();

    });


    walkInVehicleType.addEventListener('change', function () {

        selectedSpotInput.value = '';
        selectedSpotDisplay.value = '';

        updateChooseSpotButton();
        updateProceedButton();

    });


    
    floorSelect.addEventListener('change', function () {

        selectedSpotInput.value = '';
        selectedSpotDisplay.value = '';

        updateChooseSpotButton();
        updateProceedButton();

});


    function updateStartMinimum() {

        const now = new Date();

        now.setMinutes(now.getMinutes() - now.getTimezoneOffset());

        const minimumTime = now.toISOString().slice(0, 16);

        startTime.min = minimumTime;

        if (startTime.value && startTime.value < minimumTime) {
            startTime.value = '';
            endTime.value = '';

            selectedSpotInput.value = '';
            selectedSpotDisplay.value = '';

            updateEndMinimum();
            updateChooseSpotButton();
            updateProceedButton();
        }

    }

    updateStartMinimum();

    function updateEndMinimum() {

        if (startTime.value) {
            endTime.min = startTime.value;
        } else {
            endTime.min = '';
        }

    }

    updateEndMinimum();
    setInterval(updateStartMinimum, 60000);


    startTime.addEventListener('change', function () {

    updateEndMinimum();

        if (endTime.value && endTime.value <= startTime.value) {
            endTime.value = '';
        }

        selectedSpotInput.value = '';
        selectedSpotDisplay.value = '';

        updateChooseSpotButton();
        updateProceedButton();

    });


    endTime.addEventListener('change', function () {

        if (startTime.value && endTime.value <= startTime.value) {
            alert('End time must be later than start time.');
            endTime.value = '';
        }

        selectedSpotInput.value = '';
        selectedSpotDisplay.value = '';

        updateChooseSpotButton();
        updateProceedButton();

    });

    
    customerSelect.addEventListener('change', function () {



        const customerId = customerSelect.value;

        vehicleSelect.innerHTML = '<option value="">Select a Vehicle</option>';

        selectedSpotInput.value = '';
        selectedSpotDisplay.value = '';

        updateChooseSpotButton();
        updateProceedButton();

        if (!customerId) {
            return;
        }

        fetch(`/attendant/reservation/vehicles/${customerId}`)
            .then(response => {
                if (!response.ok) {
                    throw new Error('Unable to load customer vehicles.');
                }

                return response.json();
            })
            .then(vehicles => {

                if (vehicles.length === 0) {
                    vehicleSelect.innerHTML = '<option value="">No vehicles registered</option>';
                    return;
                }

                vehicles.forEach(vehicle => {

                    const option = document.createElement('option');

                    option.value = vehicle.vehicle_id;
                    option.textContent = `${vehicle.license} (${vehicle.vehicle_type})`;

                    vehicleSelect.appendChild(option);

                });

            })
            .catch(error => {
                console.error(error);
                vehicleSelect.innerHTML = '<option value="">Unable to load vehicles</option>';
            });

    });

    
    garageSelect.addEventListener('change', function () {

        const garageId = garageSelect.value;

        selectedSpotInput.value = '';
        selectedSpotDisplay.value = '';

        floorSelect.innerHTML = '<option value="">Choose a floor</option>';
        floorSelect.disabled = true;

        updateChooseSpotButton();
        updateProceedButton();

        if (!garageId) {
            return;
        }

        fetch(`/attendant/reservation/floors/${garageId}`)
            .then(response => {
                if (!response.ok) {
                    throw new Error('Unable to load garage floors.');
                }

                return response.json();
            })
            .then(floors => {

                if (floors.length === 0) {
                    floorSelect.innerHTML = '<option value="">No floors available</option>';
                    return;
                }

                floors.forEach(floor => {

                    const option = document.createElement('option');

                    option.value = floor.floor_id;
                    option.textContent = floor.floor_name;

                    floorSelect.appendChild(option);

                });

                floorSelect.disabled = false;
                updateChooseSpotButton();
                updateProceedButton();

            })
            .catch(error => {
                console.error(error);
                floorSelect.innerHTML = '<option value="">Unable to load floors</option>';
            });

    });


        proceedButton.addEventListener('click', function () {

            calculateParkingFee();

            displayReservationSummary();

            summaryModal.style.display = 'flex';

        });

        closeSummaryButton.addEventListener('click', function () {
            summaryModal.style.display = 'none';
        });

        backToBookingButton.addEventListener('click', function () {
            summaryModal.style.display = 'none';
        });

        confirmBookingButton.addEventListener('click', function () {


            const reservationData = {
                customer_type: customerTypeSelect.value,

                customer_id: customerSelect.value,
                vehicle_id: vehicleSelect.value,

                walk_in_name: walkInName.value.trim(),
                walk_in_phone: walkInPhone.value.trim(),
                vehicle_license: vehicleLicense.value.trim().toUpperCase(),
                vehicle_type: walkInVehicleType.value,

                garage_id: garageSelect.value,
                floor_id: floorSelect.value,
                spot_id: selectedSpotInput.value,

                start_time: startTime.value,
                end_time: endTime.value,

                payment_method: paymentMethodSelect.value,
                payment_type: paymentTypeSelect.value
            };

            confirmBookingButton.disabled = true;
            confirmBookingButton.textContent = 'Processing...';


            fetch('/attendant/reservation/confirm', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(reservationData)
            })
            .then(response => response.json())
            .then(data => {

                if (data.error) {
                    alert(data.error);

                    confirmBookingButton.disabled = false;
                    confirmBookingButton.textContent = 'Confirm Booking';

                    return;
                }

                ticketReference.textContent = data.ticket_reference;
                reservationCreatedAt = data.created_at;

                summaryModal.style.display = 'none';

                confirmationModal.style.display = 'flex';

                confirmationModal.classList.remove('show-animation');

                void confirmationModal.offsetWidth;

                confirmationModal.classList.add('show-animation');

                displayParkingTicket();

            })

            .catch(error => {
                console.error('Error creating reservation:', error);
                alert('Unable to create reservation. Please try again.');

                confirmBookingButton.disabled = false;
                confirmBookingButton.textContent = 'Confirm Booking';
            });



        });


        closeConfirmationButton.addEventListener('click', function () {
            confirmationModal.style.display = 'none';
            window.location.href = dashboardUrl;
        });

        printTicketButton.addEventListener('click', function () {
            window.print();
        });






});
