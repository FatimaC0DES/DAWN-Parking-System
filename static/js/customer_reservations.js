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



// Print Reservation Receipt

document.querySelectorAll('.print-receipt-button').forEach(button => {

    button.addEventListener('click', async function (event) {

        event.stopPropagation();

        const reservationId = this.dataset.reservationId;

        try {

            const response = await fetch(
                `/customer/reservations/${reservationId}/receipt`
            );

            const data = await response.json();

            if (!response.ok) {
                alert(data.error || 'Unable to retrieve receipt.');
                return;
            }

            const parkingTicketDetails = document.getElementById(
                'parking-ticket-details'
            );

            const details = [
                ['Ticket Reference', data.ticket_reference],
                ['Reservation Created', data.created_at],
                ['Garage', data.garage],
                ['Floor', data.floor],
                ['Parking Spot', data.spot],
                ['Vehicle Registration', data.vehicle],
                ['Vehicle Type', data.vehicle_type],
                ['Start Date & Time', data.start],
                ['End Date & Time', data.end],
                ['Parking Fee', `₦${data.parking_fee.toLocaleString()}`],
                ['Payment Type', data.payment_type]
            ];

            parkingTicketDetails.innerHTML = '';

            details.forEach(([label, value], index) => {

                const row = document.createElement('div');

                row.className = 'parking-ticket-row';

                if (index === 0) {
                    row.classList.add('parking-ticket-reference');
                }

                row.innerHTML = `
                    <span>${label}</span>
                    <strong>${value}</strong>
                `;

                parkingTicketDetails.appendChild(row);

            });

            window.print();

        } catch (error) {

            alert('An error occurred while retrieving the receipt.');

        }

    });

});



// Cancel Reservation Confirmation Modal

const cancelReservationModal = document.getElementById(
    'cancel-reservation-modal'
);

const cancelTicketReference = document.getElementById(
    'cancel-ticket-reference'
);

let selectedReservation = null;

const cancellationSuccessModal = document.getElementById(
    'cancellation-success-modal'
);


document.querySelectorAll('.cancel-reservation-button').forEach(button => {

    button.addEventListener('click', function (event) {

        event.stopPropagation();

        const reservationItem = this.closest('.customer-reservation-item');

        selectedReservation = {
            id: reservationItem.querySelector('.print-receipt-button').dataset.reservationId,
            ticketReference: reservationItem.querySelector('.reservation-detail').textContent
                .replace('Ticket Reference:', '')
                .trim()
        };

        cancelTicketReference.textContent = selectedReservation.ticketReference;

        const reservationPeriod = document.getElementById(
            'cancel-reservation-period'
        );

        reservationPeriod.innerHTML =
            `From <strong>${this.dataset.start}</strong> to <strong>${this.dataset.end}</strong>`;

        cancelReservationModal.classList.add('show');

        document.querySelectorAll('.reservation-dropdown-menu').forEach(menu => {
            menu.classList.remove('show');
        });

    });

});

    // Close cancellation modal using Go Back
    document.getElementById('cancel-go-back').addEventListener('click', function () {
        cancelReservationModal.classList.remove('show');
        selectedReservation = null;
    });

    // Close cancellation modal using X
    document.getElementById('cancel-modal-close').addEventListener('click', function () {
        cancelReservationModal.classList.remove('show');
        selectedReservation = null;
    });

    // Close success modal using X
    document.getElementById('cancellation-success-close').addEventListener('click', function () {
        cancellationSuccessModal.classList.remove('show');
    });


// Confirm Reservation Cancellation

document.getElementById('confirm-cancellation').addEventListener('click', async function () {

    if (!selectedReservation) {
        return;
    }

    const reservationId = selectedReservation.id;

    try {

        const response = await fetch(
            `/customer/reservations/${reservationId}/cancel`,
            {
                method: 'POST'
            }
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.error || 'Unable to cancel reservation.');
            return;
        }

        // Close the cancellation confirmation modal
        cancelReservationModal.classList.remove('show');

        // Show the cancellation success modal
        cancellationSuccessModal.classList.add('show');

        // Update the reservation status
        const reservationItem = document.querySelector(
            `.print-receipt-button[data-reservation-id="${reservationId}"]`
        ).closest('.customer-reservation-item');

        reservationItem.querySelector('.reservation-status').textContent = 'Cancelled';

        // Clear the selected reservation
        selectedReservation = null;

    } catch (error) {

        alert('An error occurred while cancelling the reservation.');

    }

});



// Close Reservation Cancellation Success Modal

document.getElementById('cancellation-success-continue').addEventListener('click', function () {

    cancellationSuccessModal.classList.remove('show');

});

