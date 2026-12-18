// Attendant Activity Dropdown Menu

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
                `/attendant/reservations/${reservationId}/receipt`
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

const cancelReservationPeriod = document.getElementById(
    'cancel-reservation-period'
);

let selectedCancellationId = null;




document.querySelectorAll('.cancel-reservation-button').forEach(button => {

    button.addEventListener('click', function (event) {

        event.stopPropagation();

        selectedCancellationId = this.dataset.reservationId;

        cancelTicketReference.textContent =
            `Ticket Reference: ${this.dataset.ticketReference}`;

        cancelReservationPeriod.textContent =
            `From ${this.dataset.start} To ${this.dataset.end}`;

        cancelReservationModal.classList.add('show');

    });

});



// Close Cancel Reservation Confirmation Modal

function closeCancelReservationModal() {
    cancelReservationModal.classList.remove('show');
    selectedCancellationId = null;
}

document.getElementById('cancel-go-back').addEventListener('click', function () {
    closeCancelReservationModal();
});

document.getElementById('cancel-modal-close').addEventListener('click', function () {
    closeCancelReservationModal();
});




const cancellationSuccessModal = document.getElementById(
    'cancellation-success-modal'
);

// Confirm Reservation Cancellation

document.getElementById('confirm-cancellation').addEventListener('click', async function () {

    if (!selectedCancellationId) {
        return;
    }

    this.disabled = true;

    try {

        const response = await fetch(
            `/attendant/reservations/${selectedCancellationId}/cancel`,
            {
                method: 'POST'
            }
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.error || 'Unable to cancel this reservation.');
            return;
        }

        closeCancelReservationModal();

        cancellationSuccessModal.classList.add('show');

    } catch (error) {

        alert('An error occurred while cancelling the reservation. Please try again.');

    } finally {

        this.disabled = false;

    }

});



document.getElementById('cancellation-success-close').addEventListener('click', function () {
    cancellationSuccessModal.classList.remove('show');
});

document.getElementById('cancellation-success-continue').addEventListener('click', function () {
    cancellationSuccessModal.classList.remove('show');
});





// Undo Check-In Confirmation Modal

const undoCheckinModal = document.getElementById('undo-checkin-modal');

const undoCheckinTicketReference = document.getElementById(
    'undo-checkin-ticket-reference'
);

const undoCheckinReservationPeriod = document.getElementById(
    'undo-checkin-reservation-period'
);

let selectedUndoCheckinId = null;

document.querySelectorAll('.undo-checkin-button').forEach(button => {

    button.addEventListener('click', function (event) {

        event.stopPropagation();

        selectedUndoCheckinId = this.dataset.reservationId;

        undoCheckinTicketReference.textContent =
            `Ticket Reference: ${this.dataset.ticketReference}`;

        undoCheckinReservationPeriod.textContent =
            `From ${this.dataset.start} To ${this.dataset.end}`;

        undoCheckinModal.classList.add('show');

    });

});



// Close Undo Check-In Confirmation Modal

function closeUndoCheckinModal() {
    undoCheckinModal.classList.remove('show');
    selectedUndoCheckinId = null;
}

document.getElementById('undo-checkin-go-back').addEventListener('click', function () {
    closeUndoCheckinModal();
});

document.getElementById('undo-checkin-modal-close').addEventListener('click', function () {
    closeUndoCheckinModal();
});





// Confirm Undo Check-In

document.getElementById('confirm-undo-checkin').addEventListener('click', async function () {

    if (!selectedUndoCheckinId) {
        return;
    }

    this.disabled = true;

    try {

        const response = await fetch(
            `/attendant/reservations/${selectedUndoCheckinId}/undo-checkin`,
            {
                method: 'POST'
            }
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.error || 'Unable to undo this check-in.');
            return;
        }

        closeUndoCheckinModal();

        undoCheckinSuccessModal.classList.add('show');

    } catch (error) {

        alert('An error occurred while undoing check-in. Please try again.');

    } finally {

        this.disabled = false;

    }

});


// Undo Check-Out Confirmation Modal

const undoCheckoutModal = document.getElementById(
    'undo-checkout-modal'
);

const undoCheckoutTicketReference = document.getElementById(
    'undo-checkout-ticket-reference'
);

const undoCheckoutReservationPeriod = document.getElementById(
    'undo-checkout-reservation-period'
);

let selectedUndoCheckoutId = null;

document.querySelectorAll('.undo-checkout-button').forEach(button => {

    button.addEventListener('click', function (event) {

        event.stopPropagation();

        selectedUndoCheckoutId = this.dataset.reservationId;

        undoCheckoutTicketReference.textContent =
            `Ticket Reference: ${this.dataset.ticketReference}`;

        undoCheckoutReservationPeriod.textContent =
            `From ${this.dataset.start} To ${this.dataset.end}`;

        undoCheckoutModal.classList.add('show');

    });

});


// Close Undo Check-Out Confirmation Modal

function closeUndoCheckoutModal() {
    undoCheckoutModal.classList.remove('show');
    selectedUndoCheckoutId = null;
}

document.getElementById('undo-checkout-go-back').addEventListener('click', function () {
    closeUndoCheckoutModal();
});

document.getElementById('undo-checkout-modal-close').addEventListener('click', function () {
    closeUndoCheckoutModal();
});

// Confirm Undo Check-Out

const undoCheckoutSuccessModal = document.getElementById(
    'undo-checkout-success-modal'
);

document.getElementById('confirm-undo-checkout').addEventListener('click', async function () {

    if (!selectedUndoCheckoutId) {
        return;
    }

    this.disabled = true;

    try {

        const response = await fetch(
            `/attendant/reservations/${selectedUndoCheckoutId}/undo-checkout`,
            {
                method: 'POST'
            }
        );

        const data = await response.json();

        if (!response.ok) {
            alert(data.error || 'Unable to undo this check-out.');
            return;
        }

        closeUndoCheckoutModal();

        undoCheckoutSuccessModal.classList.add('show');

    } catch (error) {

        alert('An error occurred while undoing check-out. Please try again.');

    } finally {

        this.disabled = false;

    }

});





// Close Undo Check-In Success Modal

const undoCheckinSuccessModal = document.getElementById(
    'undo-checkin-success-modal'
);


document.getElementById('undo-checkin-success-close').addEventListener('click', function () {
    window.location.reload();
});

document.getElementById('undo-checkin-success-continue').addEventListener('click', function () {
    window.location.reload();
});


// Close Undo Check-Out Success Modal

document.getElementById('undo-checkout-success-close').addEventListener('click', function () {
    window.location.reload();
});

document.getElementById('undo-checkout-success-continue').addEventListener('click', function () {
    window.location.reload();
});



// Search Attendant Activity by Ticket Reference

const activitySearchInput = document.getElementById(
    'activity-search-input'
);

activitySearchInput.addEventListener('input', function () {

    const searchValue = this.value.trim().toLowerCase();

    document.querySelectorAll('.customer-reservation-item').forEach(card => {

        const ticketReference = card.querySelectorAll(
            '.reservation-detail'
        )[1];

        const referenceText = ticketReference
            ? ticketReference.textContent.toLowerCase()
            : '';

        card.style.display = referenceText.includes(searchValue) ? '' : 'none';

    });

});


