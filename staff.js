document.addEventListener('DOMContentLoaded', () => {
  const role = window.localStorage.getItem('reloopRole');
  const signedIn = window.localStorage.getItem('reloopSignedIn') === 'true';
  if (!signedIn || role !== 'admin') {
    window.location.replace('staff-entry.html');
    return;
  }

  document.getElementById('signOut').addEventListener('click', () => {
    window.localStorage.removeItem('reloopSignedIn');
    window.localStorage.removeItem('reloopRole');
    window.localStorage.removeItem('reloopUser');
    window.location.replace('staff-entry.html');
  });

  const clock = document.getElementById('adminClock');
  const updateClock = () => { if (clock) clock.textContent = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }); };
  updateClock();
  window.setInterval(updateClock, 30000);
  const chartCanvas = document.getElementById('materialChart');
  if (chartCanvas && window.Chart) new window.Chart(chartCanvas, { type: 'doughnut', data: { labels: ['Plastic', 'Paper', 'Metal', 'Other'], datasets: [{ data: [42, 27, 19, 12], backgroundColor: ['#e8785f', '#d8ed67', '#75b9bd', '#123b35'], borderWidth: 0, hoverOffset: 6 }] }, options: { cutout: '72%', plugins: { legend: { display: false }, tooltip: { callbacks: { label: (context) => ` ${context.label}: ${context.raw}%` } } } } });

  const rewardRequests = document.getElementById('rewardRequests');
  const rewardCount = document.getElementById('rewardCount');
  const rewardImages = { 'Solar lamp': 'https://images.unsplash.com/photo-1508514177221-188b1cf16e9d?auto=format&fit=crop&w=160&q=80', Bicycle: 'https://images.unsplash.com/photo-1502744688674-c619d1586c9e?auto=format&fit=crop&w=160&q=80', 'School kit': 'https://images.unsplash.com/photo-1503676260728-1c00da094a0b?auto=format&fit=crop&w=160&q=80' };
  const localRequests = Object.keys(window.localStorage).filter((key) => key.startsWith('ecoReward:')).map((key) => ({ ...JSON.parse(window.localStorage.getItem(key)), email: key.slice(10), local: true }));
  const renderRewardRequests = (requests) => { rewardCount.textContent = `${requests.length} pending`; rewardRequests.innerHTML = requests.length ? requests.map((request, index) => { const title = request.gift || 'Cash payout'; const detail = request.local ? `${request.email} · Gift fulfilment` : `${request.email} · ${request.account_number} · ₦${request.amount_naira.toLocaleString()}`; return `<article class="reward-request"><img src="${rewardImages[request.gift] || rewardImages['Solar lamp']}" alt="${title}" /><div><strong>${title}</strong><small>${detail}</small></div><div class="request-actions"><button class="approve-request secondary-button" data-index="${index}" type="button">Approve</button><button class="decline-request text-button" data-index="${index}" type="button">Decline</button></div></article>`; }).join('') : '<div class="empty-state"><strong>All clear</strong><span>No reward requests are waiting for review.</span></div>'; };
  renderRewardRequests(localRequests);
  fetch('/api/payouts/review', { headers: { Authorization: `Bearer ${window.localStorage.getItem('ecoToken') || ''}` } }).then((response) => response.ok ? response.json() : { payouts: [] }).then((data) => { const pending = (data.payouts || []).filter((item) => item.status === 'Pending').map((item) => ({ ...item, local: false })); renderRewardRequests([...localRequests, ...pending]); }).catch(() => {});
  rewardRequests.addEventListener('click', async (event) => { const button = event.target.closest('button'); if (!button) return; const index = Number(button.dataset.index); const request = [...localRequests][index]; if (request?.local) { window.localStorage.removeItem(`ecoReward:${request.email}`); window.location.reload(); return; } const payouts = await fetch('/api/payouts/review', { headers: { Authorization: `Bearer ${window.localStorage.getItem('ecoToken') || ''}` } }).then((response) => response.json()); const payout = (payouts.payouts || []).filter((item) => item.status === 'Pending')[index - localRequests.length]; if (payout) { await fetch(`/api/payouts/${payout.reference}/review`, { method: 'POST', headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${window.localStorage.getItem('ecoToken') || ''}` }, body: JSON.stringify({ action: button.classList.contains('decline-request') ? 'reject' : 'approve' }) }); window.location.reload(); } });

  const liveLocations = document.getElementById('liveLocations');
  const locationCount = document.getElementById('locationCount');
  const refreshLocations = async () => { try { const response = await fetch('/api/dispatch/locations', { headers: { Authorization: `Bearer ${window.localStorage.getItem('ecoToken') || ''}` } }); const data = await response.json(); const locations = data.locations || []; locationCount.textContent = `${locations.length} active`; liveLocations.innerHTML = locations.length ? locations.map((item) => `<article class="live-location"><span class="location-dot"></span><div><strong>${item.name}</strong><small>${item.latitude}, ${item.longitude} · updated ${new Date(item.captured_at).toLocaleTimeString()}</small></div><a href="https://www.google.com/maps?q=${item.latitude},${item.longitude}" target="_blank" rel="noopener">View map</a></article>`).join('') : '<div class="empty-state"><strong>No live locations yet</strong><span>Users appear here after sharing their location.</span></div>'; } catch (error) { liveLocations.innerHTML = '<div class="empty-state"><strong>Location feed unavailable</strong><span>Refresh when the server is online.</span></div>'; } };
  refreshLocations();
  window.setInterval(refreshLocations, 30000);

  const list = document.getElementById('submissionList');
  const input = document.getElementById('scannerInput');
  const status = document.getElementById('scannerStatus');
  let submissions = JSON.parse(window.localStorage.getItem('ecoSubmissions') || '[]');
  const locationText = (item) => item.location ? `${item.location.latitude}, ${item.location.longitude}` : 'Location not shared';
  const render = (items) => {
    list.innerHTML = items.length ? items.map((item) => `<article class="submission-card"><div><span class="submission-material">${item.material}</span><h3>${item.weight} kg pickup</h3><p>${item.name || item.email} · ${item.area}, ${item.lga}, ${item.state}</p><p class="submission-location">Location: ${locationText(item)}${item.location ? ` <a href="https://www.google.com/maps?q=${item.location.latitude},${item.location.longitude}" target="_blank" rel="noopener">Open map</a>` : ''}</p><small>${new Date(item.submittedAt).toLocaleString()}</small></div><div class="barcode-wrap"><svg class="item-barcode" data-token="${item.token}" aria-label="Barcode ${item.token}"></svg><code>${item.token}</code></div></article>`).join('') : '<p class="status-line">No submitted items yet. New resident submissions will appear here.</p>';
    items.forEach((item) => { const barcode = list.querySelector(`[data-token="${item.token}"]`); if (barcode && window.JsBarcode) window.JsBarcode(barcode, item.token, { format: 'CODE128', height: 48, width: 1.4, displayValue: false, margin: 0 }); });
  };
  const findItem = () => { const token = input.value.trim().toUpperCase(); const found = submissions.find((item) => item.token === token); render(found ? [found] : submissions); status.textContent = found ? `Verified item found: ${found.material} pickup for ${found.name || found.email}.` : token ? 'No matching pickup barcode found.' : 'Showing all submitted items.'; };
  render(submissions);
  fetch('/api/dispatch', { headers: { Authorization: `Bearer ${window.localStorage.getItem('ecoToken') || ''}` } }).then((response) => response.ok ? response.json() : { pickups: [] }).then((data) => { const storedTokens = new Set(submissions.map((item) => item.token)); const persisted = (data.pickups || []).filter((item) => !storedTokens.has(item.qr_token)).map((item) => ({ ...item, token: item.qr_token, material: item.material, weight: item.estimated_weight, area: item.address, location: item.location, submittedAt: new Date().toISOString() })); submissions = [...persisted, ...submissions]; render(submissions); }).catch(() => {});
  document.getElementById('checkBarcode').addEventListener('click', findItem);
  input.addEventListener('keydown', (event) => { if (event.key === 'Enter') findItem(); });

  document.getElementById('scanBarcode').addEventListener('click', async () => {
    const video = document.getElementById('barcodeVideo');
    if (!('BarcodeDetector' in window) || !navigator.mediaDevices?.getUserMedia) { status.textContent = 'Camera scanning is unavailable here. Enter the barcode manually.'; return; }
    try {
      const detector = new BarcodeDetector({ formats: ['code_128', 'qr_code'] });
      video.hidden = false;
      video.srcObject = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } });
      await video.play();
      const scan = async () => { const codes = await detector.detect(video); if (codes[0]?.rawValue) { input.value = codes[0].rawValue; video.srcObject.getTracks().forEach((track) => track.stop()); video.hidden = true; findItem(); return; } window.requestAnimationFrame(scan); };
      scan();
      status.textContent = 'Camera active. Point it at the submitted item barcode.';
    } catch (error) { status.textContent = 'Camera permission was not granted. Enter the barcode manually.'; }
  });
});
