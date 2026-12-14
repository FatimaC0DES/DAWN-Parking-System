// User Management - Main Navigation

document.addEventListener('DOMContentLoaded', function () {

    const addUserTab = document.getElementById('add-user-tab');
    const displayUsersTab = document.getElementById('display-users-tab');

    const addUserSection = document.getElementById('add-user-section');
    const displayUsersSection = document.getElementById('display-users-section');


    addUserTab.addEventListener('click', function () {

        addUserTab.classList.add('active');
        displayUsersTab.classList.remove('active');

        addUserSection.classList.add('active');
        displayUsersSection.classList.remove('active');

    });


    displayUsersTab.addEventListener('click', function () {

        displayUsersTab.classList.add('active');
        addUserTab.classList.remove('active');

        displayUsersSection.classList.add('active');
        addUserSection.classList.remove('active');

    });



        // User Management - Category Navigation

    const adminsTab = document.getElementById('admins-tab');
    const attendantsTab = document.getElementById('attendants-tab');
    const usersTab = document.getElementById('users-tab');

    const adminsSection = document.getElementById('admins-section');
    const attendantsSection = document.getElementById('attendants-section');
    const usersSection = document.getElementById('users-section');


    const categoryTabs = [adminsTab, attendantsTab, usersTab];

    const categorySections = [
        adminsSection,
        attendantsSection,
        usersSection
    ];


    categoryTabs.forEach(function (tab, index) {

        tab.addEventListener('click', function () {

            categoryTabs.forEach(function (item) {
                item.classList.remove('active');
            });

            categorySections.forEach(function (section) {
                section.classList.remove('active');
            });

            tab.classList.add('active');
            categorySections[index].classList.add('active');

        });

    });


// User Management - Select User Row

const userRows = document.querySelectorAll('.user-management-table tbody tr.user-row');

let selectedUserRow = null;

// User Management - Action Dropdown

const userActionMenu = document.createElement('div');
userActionMenu.classList.add('user-action-menu');
userActionMenu.style.display = 'none';

document.body.appendChild(userActionMenu);


userActionMenu.innerHTML = `
    <button type="button" class="user-action-edit">Edit</button>
    <button type="button" class="user-action-status"></button>
`;

// User Management - Edit Selected User

const editUserButton = userActionMenu.querySelector('.user-action-edit');

editUserButton.addEventListener('click', function () {

    if (!selectedUserRow) {
        return;
    }
    // Prevent opening Edit again while another row is being edited
    if (document.querySelector('.user-edit-buttons')) {
        return;
    }

    // Close the action dropdown when Edit is selected
    userActionMenu.style.display = 'none';


    const editingUserRow = selectedUserRow;

    const userId = selectedUserRow.dataset.userId;
    const firstName = selectedUserRow.dataset.firstName;
    const lastName = selectedUserRow.dataset.lastName;
    const email = selectedUserRow.dataset.email;
    const phone = selectedUserRow.dataset.phone;


    // Store original values for Cancel
    const originalValues = {
        firstName: firstName,
        lastName: lastName,
        email: email,
        phone: phone
    };

    selectedUserRow.dataset.originalValues = JSON.stringify(originalValues);





    // Make the selected row editable
    const cells = editingUserRow.querySelectorAll('td');

    cells[0].innerHTML = `
        <input type="text" value="${firstName}" class="edit-first-name">
        <input type="text" value="${lastName}" class="edit-last-name">
    `;
    cells[1].innerHTML = `<input type="email" value="${email}">`;
    cells[2].innerHTML = `<input type="text" value="${phone}">`;

   // Add Save and Cancel buttons outside the table
    const editButtons = document.createElement('div');
    editButtons.classList.add('user-edit-buttons');

    editButtons.innerHTML = `
        <button type="button" class="save-user-edit">Save Changes</button>
        <button type="button" class="cancel-user-edit">Cancel</button>
    `;

    const glassPanel = document.querySelector('.garage-glass-panel');

    // Remove any previous edit buttons
    const existingEditButtons = glassPanel.querySelector('.user-edit-buttons');

    if (existingEditButtons) {
        existingEditButtons.remove();
    }

    // Add the new edit buttons
    glassPanel.appendChild(editButtons);

    // Cancel editing and restore original values
    const saveEditButton = editButtons.querySelector('.save-user-edit');

    saveEditButton.addEventListener('click', function () {

    const cells = editingUserRow.querySelectorAll('td');

    const updatedFirstName = cells[0].querySelector('.edit-first-name').value.trim();
    const updatedLastName = cells[0].querySelector('.edit-last-name').value.trim();
    const updatedEmail = cells[1].querySelector('input').value.trim();
    const updatedPhone = cells[2].querySelector('input').value.trim();

    fetch(`/admin/users/${userId}/edit`, {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json'
    },
    body: JSON.stringify({
        first_name: updatedFirstName,
        last_name: updatedLastName,
        email: updatedEmail,
        phone_number: updatedPhone
    })
})
.then(response => response.json())
.then(data => {

    if (!data.message) {
        alert(data.error || 'Unable to update user.');
        return;
    }

    alert(data.message);

// Update the row with the new details
    const cells = editingUserRow.querySelectorAll('td');

    cells[0].textContent = `${updatedFirstName} ${updatedLastName}`;
    cells[1].textContent = updatedEmail;
    cells[2].textContent = updatedPhone;

    // Update stored values for future edits
    editingUserRow.dataset.firstName = updatedFirstName;
    editingUserRow.dataset.lastName = updatedLastName;
    editingUserRow.dataset.email = updatedEmail;
    editingUserRow.dataset.phone = updatedPhone;

    // Remove Save and Cancel buttons
    editButtons.remove();

    // Clear saved original values
    delete editingUserRow.dataset.originalValues;

    // Close the action dropdown
    userActionMenu.style.display = 'none';
    selectedUserRow = null;

});




});


    const cancelEditButton = editButtons.querySelector('.cancel-user-edit');

    cancelEditButton.addEventListener('click', function () {

        const original = JSON.parse(editingUserRow.dataset.originalValues);

        const cells = editingUserRow.querySelectorAll('td');

        cells[0].textContent = `${original.firstName} ${original.lastName}`;
        cells[1].textContent = original.email;
        cells[2].textContent = original.phone;

        editButtons.remove();

        delete editingUserRow.dataset.originalValues;

        userActionMenu.style.display = 'none';
        selectedUserRow = null;

});




});



userRows.forEach(function (row) {
    row.addEventListener('click', function () {

        // Don't open the action dropdown while a user is being edited
        if (document.querySelector('.user-edit-buttons')) {
            return;
        }

    // Close dropdown if the same row is clicked again
        if (selectedUserRow === row && userActionMenu.style.display === 'block') {
            userActionMenu.style.display = 'none';
            selectedUserRow = null;
            return;
        }

        selectedUserRow = row;

        const userId = row.dataset.userId;
        const userRole = row.dataset.userRole;
        const userActive = row.dataset.userActive;

        console.log('Selected User:', userId, userRole, userActive);

        // Set the correct status action
        const statusButton = userActionMenu.querySelector('.user-action-status');

        statusButton.textContent = userActive === 'true' ? 'Deactivate' : 'Reactivate';

        // Position the dropdown below the selected row
        const rowPosition = row.getBoundingClientRect();

        userActionMenu.style.position = 'absolute';
        userActionMenu.style.top = `${window.scrollY + rowPosition.bottom}px`;
        userActionMenu.style.left = `${window.scrollX + rowPosition.left}px`;

        // Display the dropdown
        userActionMenu.style.display = 'block';



    });
});



// User Management - Deactivate / Reactivate Account

const statusButton = userActionMenu.querySelector('.user-action-status');

statusButton.addEventListener('click', function () {

    if (!selectedUserRow) {
        return;
    }

    const userId = selectedUserRow.dataset.userId;
    const userActive = selectedUserRow.dataset.userActive;

    const action = userActive === 'true' ? 'deactivate' : 'reactivate';

    const confirmation = confirm(
        `Are you sure you want to ${action} this account?`
    );

    if (!confirmation) {
    userActionMenu.style.display = 'none';
    selectedUserRow = null;
    return;
}

// Send the account status update to Flask
    fetch(`/admin/users/${userId}/status`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            action: action
        })
    })
    .then(response => response.json())
    .then(data => {

        if (!data.message) {
            alert(data.error || 'Unable to update account status.');
            return;
        }

        alert(data.message);

        // Update the account status stored on the row
        selectedUserRow.dataset.userActive = data.is_active ? 'true' : 'false';

        // Update the Account Status table cell
        const cells = selectedUserRow.querySelectorAll('td');
        cells[4].textContent = data.is_active ? 'Active' : 'Deactivated';

        // Close the dropdown
        userActionMenu.style.display = 'none';
        selectedUserRow = null;

    })
    .catch(error => {
        alert('An error occurred while updating the account.');
        console.error(error);
    });




});



// Close dropdown when clicking outside it
document.addEventListener('click', function (event) {

    if (
        !userActionMenu.contains(event.target) &&
        !event.target.closest('.user-row')
    ) {
        userActionMenu.style.display = 'none';
        selectedUserRow = null;
    }

});









});

