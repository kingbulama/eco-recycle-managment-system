document.addEventListener('DOMContentLoaded', () => {
  const user = JSON.parse(localStorage.getItem('ecoUser') || 'null');
  const token = localStorage.getItem('ecoToken');
  if (!user || user.role !== 'user' || !token) { location.replace('login.html'); return; }
  document.getElementById('complaintForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    const status = document.getElementById('complaintStatus');
    const response = await fetch('/api/support/complaints', { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` }, body: JSON.stringify({ subject: document.getElementById('complaintSubject').value, message: document.getElementById('complaintMessage').value }) });
    const result = await response.json();
    status.textContent = response.ok ? `Complaint #${result.id} submitted. Customer care will respond soon.` : (result.error || 'Unable to submit complaint.');
    if (response.ok) event.target.reset();
  });
});
