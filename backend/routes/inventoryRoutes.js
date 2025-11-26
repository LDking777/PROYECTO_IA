const express = require('express');
const router = express.Router();
const inventoryController = require('../controllers/inventoryController');
const auth = require('../middleware/authMiddleware');

router.get('/', auth, inventoryController.listItems);
router.post('/', auth, inventoryController.createItem);
router.get('/:id', auth, inventoryController.getItem);
router.put('/:id', auth, inventoryController.updateItem);
router.delete('/:id', auth, inventoryController.deleteItem);

module.exports = router;