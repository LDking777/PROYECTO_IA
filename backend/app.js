require('dotenv').config();
const express = require('express');
const cors = require('cors');
const path = require('path');
const { init } = require('./db');

const authRoutes = require('./routes/authRoutes');
const companyRoutes = require('./routes/companyRoutes');
const inventoryRoutes = require('./routes/inventoryRoutes');
const userRoutes = require('./routes/userRoutes');

const app = express();
app.use(cors());
app.use(express.json());

// Serve frontend static files (so visiting '/' doesn't return "Cannot GET /")
app.use(express.static(path.join(__dirname, '..', 'frontend')));


// Connect to DB (initialize tables)
init().catch(err => {
	console.error('Failed to initialize DB:', err);
	process.exit(1);
});

// Routes
app.use('/api/auth', authRoutes);
app.use('/api/companies', companyRoutes);
app.use('/api/inventory', inventoryRoutes);
app.use('/api/users', userRoutes);

// If no API route matched, and a frontend file exists, serve index.html
app.get('/', (req, res) => {
	res.sendFile(path.join(__dirname, '..', 'frontend', 'index.html'));
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => console.log(`Server running on port ${PORT}`));
