const sidebar = document.getElementById('sidebar');
const toggleBtn = document.getElementById('toggleBtn');

if (toggleBtn && sidebar) {
  toggleBtn.addEventListener('click', () => {
    sidebar.classList.toggle('collapsed');
  });
}

function showToast(msg, duration=2600){
  const t = document.createElement('div');
  t.className = 'toast show';
  t.textContent = msg;
  Object.assign(t.style, {position:'fixed', right:'18px', top:'18px', zIndex:9999});
  document.body.appendChild(t);
  setTimeout(()=> { t.classList.remove('show'); setTimeout(()=>t.remove(),400); }, duration);
}
