// Interactive Itinerary Activity Toggle
async function toggleActivity(itemId, checkboxElement) {
  try {
    const response = await fetch(`/itinerary/activity/${itemId}/toggle`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'X-Requested-With': 'XMLHttpRequest'
      }
    });

    const data = await response.json();
    if (data.success) {
      const itemRow = document.getElementById(`activity-row-${itemId}`);
      if (itemRow) {
        if (data.completed) {
          itemRow.classList.add('text-muted');
          itemRow.querySelector('.activity-text').style.textDecoration = 'line-through';
        } else {
          itemRow.classList.remove('text-muted');
          itemRow.querySelector('.activity-text').style.textDecoration = 'none';
        }
      }
    } else {
      checkboxElement.checked = !checkboxElement.checked;
      alert(data.message || 'Error updating status');
    }
  } catch (err) {
    console.error('Error toggling activity:', err);
    checkboxElement.checked = !checkboxElement.checked;
  }
}
