document.addEventListener('DOMContentLoaded', () => {
  document.title = 'Eco Recycle Management System | Access';
  document.querySelectorAll('.brand-mark').forEach((brand) => { brand.innerHTML = '<span class="brand-orbit"></span><span>eco recycle<span class="brand-dot">.</span></span>'; });
  const tabs = document.querySelectorAll('[data-auth-tab]');
  const loginPanel = document.getElementById('loginPanel');
  const registerPanel = document.getElementById('registerPanel');
  const adminPanel = document.getElementById('adminPanel');
  const message = document.getElementById('authMessage');
  const showMessage = (text, isError = false) => { message.textContent = text; message.className = `auth-message ${isError ? 'is-error' : 'is-success'}`; };
  const goToWorkspace = (role, account = null) => { const user = account || { name: 'Amaka Okafor', organisation: 'ReLoop Nigeria', email: 'amaka@reloop.ng', role }; window.localStorage.setItem('ecoUser', JSON.stringify({ ...user, role: 'user' })); window.localStorage.setItem('reloopRole', 'user'); window.localStorage.setItem('reloopSignedIn', 'true'); window.localStorage.setItem('reloopUser', JSON.stringify({ ...user, role: 'user' })); window.location.href = 'index.html'; };
  const adminEmail = 'admin@ecorecycle.local';
  const adminPassword = 'ECO-ZAHRADDENSULEIMAN-2026';
  document.getElementById('adminLoginEmail').value = adminEmail;
  document.getElementById('adminLoginPassword').value = adminPassword;
  tabs.forEach((tab) => tab.addEventListener('click', () => { const view = tab.dataset.authTab; tabs.forEach((item) => item.classList.toggle('active', item === tab)); loginPanel.hidden = view !== 'login'; registerPanel.hidden = view !== 'register'; adminPanel.hidden = view !== 'admin'; message.textContent = ''; }));
  document.querySelector('.password-toggle').addEventListener('click', (event) => { const input = document.getElementById('loginPassword'); input.type = input.type === 'password' ? 'text' : 'password'; event.currentTarget.textContent = input.type === 'password' ? 'Show' : 'Hide'; });
  document.querySelector('.admin-password-toggle').addEventListener('click', (event) => { const input = document.getElementById('adminLoginPassword'); input.type = input.type === 'password' ? 'text' : 'password'; event.currentTarget.textContent = input.type === 'password' ? 'Show' : 'Hide'; });
  document.getElementById('loginForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    const email = document.getElementById('loginEmail').value.trim().toLowerCase();
    const password = document.getElementById('loginPassword').value;
    const role = 'user';
    try {
      const response = await fetch('/api/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email, password }) });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(result.error || 'The server could not complete sign in.');
      window.localStorage.setItem('ecoToken', result.access_token);
      showMessage('Access granted. Opening your workspace...');
      window.setTimeout(() => goToWorkspace('user', result.user), 450);
    } catch (error) { showMessage(error.message, true); }
  });
  document.getElementById('registerForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    const name = document.getElementById('registerName').value.trim();
    const organisation = document.getElementById('registerOrg').value.trim();
    const email = document.getElementById('registerEmail').value.trim().toLowerCase();
    const password = document.getElementById('registerPassword').value;
    const role = document.getElementById('registerRole').value;
    try {
      const response = await fetch('/api/auth/register', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name, organisation, email, password, role }) });
      const result = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(result.error || 'The server could not create this account.');
      document.querySelector('[data-auth-tab="login"]').click();
      document.getElementById('loginEmail').value = email;
      document.getElementById('loginPassword').value = '';
      showMessage('Account created. Sign in with your new credentials to continue.');
    } catch (error) { showMessage(error.message, true); }
  });
  document.getElementById('adminLoginForm').addEventListener('submit', async (event) => {
    event.preventDefault();
    try {
      const response = await fetch('/api/auth/login', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ email: document.getElementById('adminLoginEmail').value.trim().toLowerCase(), password: document.getElementById('adminLoginPassword').value }) });
      const result = await response.json().catch(() => ({}));
      if (!response.ok || result.user?.role !== 'Admin') throw new Error(result.error || 'Certified admin credentials were not accepted.');
      localStorage.setItem('ecoToken', result.access_token); localStorage.setItem('reloopSignedIn', 'true'); localStorage.setItem('reloopRole', 'admin'); localStorage.setItem('reloopUser', JSON.stringify(result.user));
      showMessage('Admin access verified. Opening control centre...');
      window.setTimeout(() => { window.location.href = 'admin.html'; }, 350);
    } catch (error) { showMessage(error.message, true); }
  });
});