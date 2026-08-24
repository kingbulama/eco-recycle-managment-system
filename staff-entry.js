document.addEventListener('DOMContentLoaded', () => {
  const form = document.getElementById('staffEntryForm');
  const code = document.getElementById('staffCode');
  const message = document.getElementById('staffEntryMessage');
  const expectedCode = 'ECO-ZAHRADDESULEIMAN-2026';

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    if (code.value.trim().toUpperCase() !== expectedCode) {
      message.textContent = 'That access code is not recognised.';
      message.className = 'auth-message is-error';
      return;
    }
    try {
      const response = await fetch('/api/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email: document.getElementById('staffUsername').value.trim().toLowerCase(), password: code.value.trim() }) });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(result.error || 'Admin account is unavailable.');
      window.localStorage.setItem('ecoToken', result.access_token);
      window.localStorage.setItem('reloopSignedIn', 'true');
      window.localStorage.setItem('reloopRole', 'admin');
      window.localStorage.setItem('reloopUser', JSON.stringify(result.user));
      message.textContent = 'Verified. Opening control centre...';
      message.className = 'auth-message is-success';
      window.setTimeout(() => { window.location.href = 'admin.html'; }, 350);
    } catch (error) { message.textContent = error.message; message.className = 'auth-message is-error'; }
  });
});
