// static/app.js

async function sendAction(endpoint) {
    const processInput = document.getElementById('process').value.trim();
    const valueInput = document.getElementById('value').value.trim();
    const logOutput = document.getElementById('output');
    const addressList = document.getElementById('address-list');

    // Basic validation before sending to Python
    if (endpoint !== '/reset') {
        if (!processInput) {
            logOutput.innerText = "Error: Please enter a target process name.";
            return;
        }
        if (valueInput === "" || isNaN(valueInput)) {
            logOutput.innerText = "Error: Please enter a valid integer.";
            return;
        }
    }

    logOutput.innerText = "Processing...";

    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                process: processInput,
                value: parseInt(valueInput, 10)
            })
        });

        const data = await response.json();
        logOutput.innerText = data.message;

        // Render found memory addresses if returned by Python
        addressList.innerHTML = "";
        if (data.addresses && data.addresses.length > 0) {
            data.addresses.forEach(addr => {
                const li = document.createElement('li');
                li.textContent = addr;
                addressList.appendChild(li);
            });
        }
    } catch (error) {
        logOutput.innerText = `Connection error: ${error.message}`;
    }
}

// Attach event listeners once the DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('btn-scan').addEventListener('click', () => sendAction('/scan'));
    document.getElementById('btn-write').addEventListener('click', () => sendAction('/write'));
    document.getElementById('btn-reset').addEventListener('click', () => sendAction('/reset'));
});
