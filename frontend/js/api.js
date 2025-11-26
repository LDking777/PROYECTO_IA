const API = window.location.origin + '/api';

function getToken() {
  return localStorage.getItem('token');
}

function setToken(t) {
  if (t) localStorage.setItem('token', t);
  else localStorage.removeItem('token');
}

async function request(path, opts = {}) {
  opts.headers = opts.headers || {};
  if (!opts.headers['Content-Type'] && !(opts.body instanceof FormData)) {
    opts.headers['Content-Type'] = 'application/json';
  }
  const token = getToken();
  if (token) opts.headers['Authorization'] = `Bearer ${token}`;
  const res = await fetch(API + path, opts);
  if (res.status === 204) return null;
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw { status: res.status, body: data };
  return data;
}

// Expose helpers globally
window.getToken = getToken;
window.setToken = setToken;
window.request = request;
