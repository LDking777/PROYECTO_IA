const db = require('../db');

async function createUser({ name, email, password }) {
  // Try preferred schema (email, password_hash, full_name), fallback to legacy (name,email,password)
  try {
    const res = await db.query(
      'INSERT INTO users (email, password_hash, full_name) VALUES ($1, $2, $3) RETURNING id, email, password_hash, full_name, created_at',
      [email, password, name]
    );
    const row = res.rows[0];
    return { id: row.id, email: row.email, name: row.full_name, created_at: row.created_at };
  } catch (err) {
    // Fallback for older schema: (name, email, password)
    try {
      const res2 = await db.query(
        'INSERT INTO users (name, email, password) VALUES ($1, $2, $3) RETURNING id, name, email, created_at',
        [name, email, password]
      );
      const row = res2.rows[0];
      return { id: row.id, email: row.email, name: row.name, created_at: row.created_at };
    } catch (err2) {
      throw err; // rethrow original
    }
  }
}

async function findByEmail(email) {
  const res = await db.query('SELECT id, email, password_hash, full_name FROM users WHERE email=$1', [email]);
  const row = res.rows[0];
  if (!row) return null;
  return { id: row.id, email: row.email, password: row.password_hash, name: row.full_name };
}

async function getUsers() {
  const res = await db.query('SELECT id, email, full_name, created_at FROM users ORDER BY id DESC');
  return res.rows.map(r => ({ id: r.id, email: r.email, name: r.full_name, created_at: r.created_at }));
}

async function getUserById(id) {
  const res = await db.query('SELECT id, email, full_name FROM users WHERE id=$1', [id]);
  const r = res.rows[0];
  if (!r) return null;
  return { id: r.id, email: r.email, name: r.full_name };
}

async function updateUser(id, { name, email, password }) {
  if (password) {
    const res = await db.query(
      'UPDATE users SET email=$1, password_hash=$2, full_name=$3 WHERE id=$4 RETURNING id, email, full_name',
      [email, password, name, id]
    );
    const r = res.rows[0];
    return { id: r.id, email: r.email, name: r.full_name };
  }
  const res = await db.query(
    'UPDATE users SET email=$1, full_name=$2 WHERE id=$3 RETURNING id, email, full_name',
    [email, name, id]
  );
  const r = res.rows[0];
  return { id: r.id, email: r.email, name: r.full_name };
}

async function deleteUser(id) {
  await db.query('DELETE FROM users WHERE id=$1', [id]);
}

module.exports = { createUser, findByEmail, getUsers, getUserById, updateUser, deleteUser };