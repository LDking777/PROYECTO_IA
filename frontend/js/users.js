// Users management with DataTables
let usersTable;
const logoutBtn = document.getElementById('logoutBtn');
logoutBtn.onclick = () => { setToken(null); window.location.href = 'login.html'; };

async function fetchUsers() {
  try {
    const data = await request('/users');
    return data;
  } catch (err) {
    if (err.status === 401) window.location.href = 'login.html';
    else throw err;
  }
}

function renderTable(data) {
  if (usersTable) {
    usersTable.clear();
    usersTable.rows.add(data);
    usersTable.draw();
    return;
  }

  usersTable = $('#usersTable').DataTable({
    data: data,
    columns: [
      { data: 'id' },
      { data: 'name' },
      { data: 'email' },
      { data: 'created_at', render: (d) => d ? new Date(d).toLocaleString() : '' },
      { data: null, orderable: false, render: (row) => {
        return `
          <button class="edit-btn" data-id="${row.id}">Editar</button>
          <button class="del-btn" data-id="${row.id}">Eliminar</button>
        `;
      }}
    ]
  });

  $('#usersTable tbody').on('click', 'button.edit-btn', async function () {
    const id = $(this).data('id');
    try {
      const user = await request(`/users/${id}`);
      const newName = prompt('Nombre:', user.name || '');
      const newEmail = prompt('Email:', user.email || '');
      if (newName && newEmail) {
        await request(`/users/${id}`, { method: 'PUT', body: JSON.stringify({ name: newName, email: newEmail }) });
        reload();
      }
    } catch (err) {
      alert(err.body?.message || 'Error');
    }
  });

  $('#usersTable tbody').on('click', 'button.del-btn', async function () {
    const id = $(this).data('id');
    if (!confirm('¿Eliminar usuario?')) return;
    try {
      await request(`/users/${id}`, { method: 'DELETE' });
      reload();
    } catch (err) {
      alert(err.body?.message || 'Error eliminando');
    }
  });
}

async function reload() {
  const data = await fetchUsers();
  renderTable(data);
}

// Create user form
document.getElementById('userForm').onsubmit = async (e) => {
  e.preventDefault();
  const name = document.getElementById('userName').value;
  const email = document.getElementById('userEmail').value;
  const password = document.getElementById('userPassword').value;
  try {
    await request('/users', { method: 'POST', body: JSON.stringify({ name, email, password }) });
    document.getElementById('userName').value='';
    document.getElementById('userEmail').value='';
    document.getElementById('userPassword').value='';
    reload();
  } catch (err) {
    alert(err.body?.message || 'Error creando usuario');
  }
};

// Init
reload();
