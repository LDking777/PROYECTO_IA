const API = 'http://localhost:5000/api';
let token = null;

async function request(path, opts = {}) {
  opts.headers = opts.headers || {};
  opts.headers['Content-Type'] = 'application/json';
  if (token) opts.headers['Authorization'] = `Bearer ${token}`;
  const res = await fetch(API + path, opts);
  return res.json();
}

// Auth
document.getElementById('loginBtn').onclick = async () => {
  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;
  const res = await request('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) });
  if (res.token) {
    token = res.token;
    alert('Logged in');
    loadCompanies();
    loadItems();
  } else alert(res.message || 'Login failed');
};

// Companies
document.getElementById('companyForm').onsubmit = async (e) => {
  e.preventDefault();
  const name = document.getElementById('companyName').value;
  const address = document.getElementById('companyAddress').value;
  const res = await request('/companies', { method: 'POST', body: JSON.stringify({ name, address }) });
  document.getElementById('companyName').value = '';
  document.getElementById('companyAddress').value = '';
  loadCompanies();
};

async function loadCompanies() {
  const res = await request('/companies');
  const list = document.getElementById('companyList');
  list.innerHTML = '';
  (res || []).forEach(c => {
    const li = document.createElement('li');
    li.textContent = `${c.id}: ${c.name} (${c.address || ''})`;
    list.appendChild(li);
  });
}

// Inventory
document.getElementById('itemForm').onsubmit = async (e) => {
  e.preventDefault();
  const company_id = document.getElementById('itemCompanyId').value;
  const name = document.getElementById('itemName').value;
  const quantity = parseInt(document.getElementById('itemQuantity').value || '0', 10);
  await request('/inventory', { method: 'POST', body: JSON.stringify({ company_id, name, quantity }) });
  document.getElementById('itemCompanyId').value = '';
  document.getElementById('itemName').value = '';
  document.getElementById('itemQuantity').value = '';
  loadItems();
};

async function loadItems() {
  const res = await request('/inventory');
  const list = document.getElementById('itemList');
  list.innerHTML = '';
  (res || []).forEach(i => {
    const li = document.createElement('li');
    li.textContent = `${i.id}: ${i.name} (company ${i.company_id}) — qty ${i.quantity}`;
    list.appendChild(li);
  });
}

// Try to load without auth (will return 401 until logged in)
loadCompanies();
loadItems();
