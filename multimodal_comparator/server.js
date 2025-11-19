const express = require('express');
const mongoose = require('mongoose');
const routes = require('./routes');
const dbConfig = require('../database/config');

const app = express();
app.use(express.json());

mongoose.connect(dbConfig.mongoURI);

app.use('/api', routes);

app.listen(3001, () => console.log('Backend running on port 3001'));

const router = express.Router();
const userController = require('../controllers/userController');

router.get('/users', userController.getAllUsers);
router.post('/users', userController.createUser);

module.exports = router;

const User = require('../models/User');

exports.getAllUsers = async (req, res) => {
  const users = await User.find();
  res.json(users);
};

exports.createUser = async (req, res) => {
  const user = new User(req.body);
  await user.save();
  res.status(201).json(user);
};

const userSchema = new mongoose.Schema({
  name: String,
  email: String
});
module.exports = mongoose.model('User', userSchema);

module.exports = {
  mongoURI: 'mongodb://localhost:27017/codeLoxDB'
};