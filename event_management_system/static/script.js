document.addEventListener('DOMContentLoaded', function() {
    // 1. Select all the form elements we need to watch
    const eventTypeSelect = document.querySelector('select[name="event_type"]');
    const guestInput = document.querySelector('input[name="guests"]');
    const packageSelect = document.querySelector('select[name="package"]');
    const serviceCheckboxes = document.querySelectorAll('input[name="services"]');
    const emiSelect = document.querySelector('select[name="emi_months"]');
    const priceDisplay = document.getElementById('price-display');

    // 2. Define the Calculation Logic
    function calculateTotal() {
        // Step A: Get dynamic base price from the dropdown
        let basePrice = 0;
        if (eventTypeSelect && eventTypeSelect.selectedIndex > -1) {
            const selectedOption = eventTypeSelect.options[eventTypeSelect.selectedIndex];
            // Read the data-price attribute we added in the HTML
            basePrice = parseFloat(selectedOption.getAttribute('data-price')) || 0;
        }
        
        let total = basePrice;
        
        // Step B: Calculate Food Cost
        const guests = parseInt(guestInput.value) || 0;
        const packageType = packageSelect ? packageSelect.value : 'Veg';
        const plateCost = (packageType === 'Veg') ? 300 : 500;
        total += (guests * plateCost);

        // Step C: Add Service Costs
        serviceCheckboxes.forEach(box => {
            if (box.checked) {
                if (box.value === 'Decoration') total += 10000;
                if (box.value === 'Music') total += 5000;
                if (box.value === 'Photography') total += 8000;
            }
        });

        // Step D: EMI Calculation
        const months = parseInt(emiSelect.value) || 1;
        const emi = (total / months).toFixed(2);

        // 3. Update the Screen Output
        if (priceDisplay) {
            priceDisplay.innerHTML = `
                Base Package Price: ₹${basePrice} <br>
                Estimated Total: ₹${total} <br>
                Monthly EMI (${months} mo): ₹${emi}
            `;
        }
    }

    // 4. Attach Event Listeners (Triggers calculation when anything changes)
    if (eventTypeSelect) eventTypeSelect.addEventListener('change', calculateTotal);
    if (guestInput) guestInput.addEventListener('input', calculateTotal);
    if (packageSelect) packageSelect.addEventListener('change', calculateTotal);
    if (emiSelect) emiSelect.addEventListener('change', calculateTotal);
    
    serviceCheckboxes.forEach(box => {
        box.addEventListener('change', calculateTotal);
    });
    
    // Run the calculation once immediately when the page loads
    calculateTotal();
});