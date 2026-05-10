const jwt = require('jsonwebtoken')
const User = require('../models/User')

/** Attaches req.user when a valid Bearer token is present; always calls next(). */
const optionalAuth = async (req, res, next) => {
  try {
    const token = req.header('Authorization')?.replace('Bearer ', '')
    if (!token) return next()

    const decoded = jwt.verify(token, process.env.JWT_SECRET)
    const user = await User.findById(decoded.userId)
    if (user) req.user = user
  } catch {
    /* invalid token — treat as anonymous */
  }
  next()
}

module.exports = optionalAuth
