// Companies page logic
const companyForm = document.getElementById('companyForm');
const companyList = document.getElementById('companyList');
const logoutBtn = document.getElementById('logoutBtn');

logoutBtn.onclick = () => {
  setToken(null);
  window.location.href = 'login.html';
};

companyForm.onsubmit = async (e) => {
  e.preventDefault();
  const name = document.getElementById('companyName').value;
  const description = document.getElementById('companyDescription').value;
  try {
    await request('/companies', { method: 'POST', body: JSON.stringify({ name, description }) });
    document.getElementById('companyName').value = '';
    document.getElementById('companyDescription').value = '';
    loadCompanies();
  } catch (err) {
    if (err.status === 401) window.location.href = 'login.html';
    else alert(err.body?.message || 'Error creating company');
  }
};

async function loadCompanies() {
  try {
    const res = await request('/companies');
    companyList.innerHTML = '';
    (res || []).forEach(c => {
      const li = document.createElement('li');
      li.textContent = `${c.id}: ${c.name} — ${c.description || ''}`;
      companyList.appendChild(li);
    });
  } catch (err) {
    if (err.status === 401) window.location.href = 'login.html';
    else companyList.innerHTML = '<li>Error loading companies</li>';
  }
}

loadCompanies();
