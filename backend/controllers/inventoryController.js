const inventoryModel = require('../models/inventoryModel');

async function createItem(req, res) {
  try {
    const item = await inventoryModel.createItem(req.body);
    res.json(item);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function listItems(req, res) {
  try {
    const items = await inventoryModel.getItems(req.query.company_id);
    res.json(items);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function getItem(req, res) {
  try {
    const item = await inventoryModel.getItemById(req.params.id);
    if (!item) return res.status(404).json({ message: 'Not found' });
    res.json(item);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function updateItem(req, res) {
  try {
    const updated = await inventoryModel.updateItem(req.params.id, req.body);
    res.json(updated);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function deleteItem(req, res) {
  try {
    await inventoryModel.deleteItem(req.params.id);
    res.json({ message: 'Deleted' });
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

module.exports = { createItem, listItems, getItem, updateItem, deleteItem };