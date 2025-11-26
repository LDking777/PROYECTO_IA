const companyModel = require('../models/companyModel');

async function createCompany(req, res) {
  try {
    // Assign the authenticated user as owner if available
    const payload = req.user || {};
    const owner_id = payload.id || req.body.owner_id || null;
    const company = await companyModel.createCompany({ ...req.body, owner_id });
    res.json(company);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function listCompanies(req, res) {
  try {
    const companies = await companyModel.getCompanies();
    res.json(companies);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function getCompany(req, res) {
  try {
    const company = await companyModel.getCompanyById(req.params.id);
    if (!company) return res.status(404).json({ message: 'Not found' });
    res.json(company);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function updateCompany(req, res) {
  try {
    const updated = await companyModel.updateCompany(req.params.id, req.body);
    res.json(updated);
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

async function deleteCompany(req, res) {
  try {
    await companyModel.deleteCompany(req.params.id);
    res.json({ message: 'Deleted' });
  } catch (err) {
    console.error(err);
    res.status(500).json({ message: 'Server error' });
  }
}

module.exports = { createCompany, listCompanies, getCompany, updateCompany, deleteCompany };