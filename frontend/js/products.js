// Products / inventory page logic
const itemForm = document.getElementById('itemForm');
const itemList = document.getElementById('itemList');
const logoutBtnP = document.getElementById('logoutBtn');

logoutBtnP.onclick = () => {
  setToken(null);
  window.location.href = 'login.html';
};

itemForm.onsubmit = async (e) => {
  e.preventDefault();
  const company_id = document.getElementById('itemCompanyId').value;
  const sku = document.getElementById('itemSku').value || undefined;
  const name = document.getElementById('itemName').value;
  const quantity = parseInt(document.getElementById('itemQuantity').value || '0', 10);
  const price = parseFloat(document.getElementById('itemPrice').value || '0');
  try {
    await request('/inventory', { method: 'POST', body: JSON.stringify({ company_id, sku, name, quantity, price }) });
    document.getElementById('itemCompanyId').value = '';
    document.getElementById('itemSku').value = '';
    document.getElementById('itemName').value = '';
    document.getElementById('itemQuantity').value = '0';
    document.getElementById('itemPrice').value = '';
    loadItems();
  } catch (err) {
    if (err.status === 401) window.location.href = 'login.html';
    else alert(err.body?.message || 'Error creating item');
  }
};

async function loadItems() {
  try {
    const res = await request('/inventory');
    itemList.innerHTML = '';
    (res || []).forEach(i => {
      const li = document.createElement('li');
      li.textContent = `${i.id}: ${i.name} (company ${i.company_id}) — qty ${i.quantity} — $${i.price}`;
      itemList.appendChild(li);
    });
  } catch (err) {
    if (err.status === 401) window.location.href = 'login.html';
    else itemList.innerHTML = '<li>Error loading items</li>';
  }
}

loadItems();
