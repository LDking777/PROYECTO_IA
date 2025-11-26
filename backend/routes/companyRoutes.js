const express = require('express');
const router = express.Router();
const companyController = require('../controllers/companyController');
const auth = require('../middleware/authMiddleware');

router.get('/', auth, companyController.listCompanies);
router.post('/', auth, companyController.createCompany);
router.get('/:id', auth, companyController.getCompany);
router.put('/:id', auth, companyController.updateCompany);
router.delete('/:id', auth, companyController.deleteCompany);

module.exports = router;