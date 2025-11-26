// Login page logic
document.getElementById('loginForm').onsubmit = async (e) => {
  e.preventDefault();
  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;
  try {
    const res = await request('/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) });
    if (res.token) {
      setToken(res.token);
      alert('Logged in');
      window.location.href = 'companies.html';
    } else {
      alert(res.message || 'Login failed');
    }
  } catch (err) {
    alert(err.body?.message || 'Login error');
  }
};

// Register
document.getElementById('registerForm').onsubmit = async (e) => {
  e.preventDefault();
  const name = document.getElementById('regName').value;
  const email = document.getElementById('regEmail').value;
  const password = document.getElementById('regPassword').value;
  try {
    const res = await request('/auth/register', { method: 'POST', body: JSON.stringify({ name, email, password }) });
    if (res.token) {
      setToken(res.token);
      alert('Registered and logged in');
      window.location.href = 'companies.html';
    } else {
      alert(res.message || 'Register failed');
    }
  } catch (err) {
    alert(err.body?.message || 'Register error');
  }
};
