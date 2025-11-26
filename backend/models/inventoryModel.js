const db = require('../db');

async function createItem({ company_id, sku, name, description, quantity, price }) {
  const res = await db.query(
    'INSERT INTO inventories (company_id, sku, name, description, quantity, price) VALUES ($1, $2, $3, $4, $5, $6) RETURNING *',
    [company_id, sku || null, name, description || null, quantity || 0, price || 0]
  );
  return res.rows[0];
}

async function getItems(company_id) {
  if (company_id) {
    const res = await db.query('SELECT * FROM inventories WHERE company_id=$1 ORDER BY id DESC', [company_id]);
    return res.rows;
  }
  const res = await db.query('SELECT * FROM inventories ORDER BY id DESC');
  return res.rows;
}

async function getItemById(id) {
  const res = await db.query('SELECT * FROM inventories WHERE id=$1', [id]);
  return res.rows[0];
}

async function updateItem(id, { sku, name, description, quantity, price }) {
  const res = await db.query(
    'UPDATE inventories SET sku=$1, name=$2, description=$3, quantity=$4, price=$5 WHERE id=$6 RETURNING *',
    [sku || null, name, description || null, quantity || 0, price || 0, id]
  );
  return res.rows[0];
}

async function deleteItem(id) {
  await db.query('DELETE FROM inventories WHERE id=$1', [id]);
}

module.exports = { createItem, getItems, getItemById, updateItem, deleteItem };