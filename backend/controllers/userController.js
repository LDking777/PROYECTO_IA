const bcrypt = require('bcrypt');
const userModel = require('../models/userModel');

async function listUsers(req, res) {
  try {
    const users = await userModel.getUsers();
    res.json(users);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function getUser(req, res) {
  try {
    const u = await userModel.getUserById(req.params.id);
    if (!u) return res.status(404).json({ message: 'Not found' });
    res.json(u);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function createUser(req, res) {
  try {
    const { name, email, password } = req.body;
    const hashed = await bcrypt.hash(password, 10);
    const user = await userModel.createUser({ name, email, password: hashed });
    res.json(user);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function updateUser(req, res) {
  try {
    const { name, email, password } = req.body;
    const hashed = password ? await bcrypt.hash(password, 10) : undefined;
    const updated = await userModel.updateUser(req.params.id, { name, email, password: hashed });
    res.json(updated);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function deleteUser(req, res) {
  try {
    await userModel.deleteUser(req.params.id);
    res.json({ message: 'Deleted' });
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

module.exports = { listUsers, getUser, createUser, updateUser, deleteUser };
