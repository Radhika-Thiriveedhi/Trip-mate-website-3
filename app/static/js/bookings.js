// Dynamic Traveler fields generator for Package Booking
function updateTravelerFields(count, unitPrice) {
  const container = document.getElementById('travelers-fields-container');
  if (!container) return;

  const currentCount = parseInt(count) || 1;
  container.innerHTML = '';

  for (let i = 0; i < currentCount; i++) {
    const card = document.createElement('div');
    card.className = 'traveler-form-card mb-3';
    card.innerHTML = `
      <h6 class="fw-bold mb-3 text-secondary"><i class="bi bi-person-badge me-1"></i> Traveler ${i + 1} ${i === 0 ? '(Primary Contact)' : ''}</h6>
      <div class="row g-3">
        <div class="col-md-5">
          <label class="form-label small fw-semibold">Full Name</label>
          <input type="text" name="traveler_name_${i}" class="form-control form-control-sm" placeholder="Full Name as per ID" required>
        </div>
        <div class="col-md-2">
          <label class="form-label small fw-semibold">Age</label>
          <input type="number" name="traveler_age_${i}" class="form-control form-control-sm" min="1" max="110" value="26" required>
        </div>
        <div class="col-md-2">
          <label class="form-label small fw-semibold">Gender</label>
          <select name="traveler_gender_${i}" class="form-select form-select-sm">
            <option value="Male">Male</option>
            <option value="Female">Female</option>
            <option value="Other">Other</option>
          </select>
        </div>
        <div class="col-md-3">
          <label class="form-label small fw-semibold">Phone (Optional)</label>
          <input type="tel" name="traveler_phone_${i}" class="form-control form-control-sm" placeholder="+91 98765 43210">
        </div>
      </div>
    `;
    container.appendChild(card);
  }

  // Update total calculation summary
  const summaryCount = document.getElementById('summary-traveler-count');
  const summaryTotal = document.getElementById('summary-total-amount');

  if (summaryCount) summaryCount.textContent = currentCount;
  if (summaryTotal && unitPrice) {
    const total = currentCount * parseFloat(unitPrice);
    summaryTotal.textContent = '₹' + total.toLocaleString('en-IN');
  }
}
