const db = require('../db');

async function createCompany({ name, description, owner_id }) {
  const res = await db.query(
    'INSERT INTO companies (name, description, owner_id) VALUES ($1, $2, $3) RETURNING *',
    [name, description, owner_id]
  );
  return res.rows[0];
}

async function getCompanies() {
  const res = await db.query('SELECT * FROM companies ORDER BY id DESC', []);
  return res.rows;
}

async function getCompanyById(id) {
  const res = await db.query('SELECT * FROM companies WHERE id=$1', [id]);
  return res.rows[0];
}

async function updateCompany(id, { name, description }) {
  const res = await db.query(
    'UPDATE companies SET name=$1, description=$2 WHERE id=$3 RETURNING *',
    [name, description, id]
  );
  return res.rows[0];
}

async function deleteCompany(id) {
  await db.query('DELETE FROM companies WHERE id=$1', [id]);
}

module.exports = { createCompany, getCompanies, getCompanyById, updateCompany, deleteCompany };