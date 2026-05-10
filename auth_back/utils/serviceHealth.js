/**
 * HTTP probes for downstream PathWise services (used by admin /system/health).
 */
const axios = require('axios')

const DEFAULT_TIMEOUT_MS = parseInt(process.env.HEALTH_CHECK_TIMEOUT_MS || '4500', 10)

/**
 * @param {object} opts
 * @param {string} opts.name
 * @param {string} opts.healthUrl
 * @param {number} [opts.timeoutMs]
 * @returns {Promise<object>}
 */
async function probeService({ name, healthUrl, timeoutMs = DEFAULT_TIMEOUT_MS }) {
  const started = Date.now()
  const base = {
    name,
    healthUrl,
    lastCheck: new Date().toISOString()
  }

  try {
    const res = await axios.get(healthUrl, {
      timeout: timeoutMs,
      validateStatus: () => true,
      headers: { Accept: 'application/json' }
    })
    const elapsed = Date.now() - started
    const body = res.data && typeof res.data === 'object' ? res.data : {}

    if (res.status < 200 || res.status >= 300) {
      return {
        ...base,
        status: 'offline',
        responseMs: elapsed,
        detail: `HTTP ${res.status}`,
        uptime: '—'
      }
    }

    const topStatus = (body.status || '').toString().toLowerCase()

    if (topStatus === 'unhealthy' || topStatus === 'error') {
      return {
        ...base,
        status: 'offline',
        responseMs: elapsed,
        detail: body.error || body.detail || body.message || 'Reported unhealthy',
        uptime: '—'
      }
    }

    if (topStatus === 'degraded') {
      return {
        ...base,
        status: 'degraded',
        responseMs: elapsed,
        detail: body.detail || body.message || 'Degraded',
        uptime: '—'
      }
    }

    if (body.database === 'disconnected') {
      return {
        ...base,
        status: 'degraded',
        responseMs: elapsed,
        detail: body.error || 'API up, database disconnected',
        uptime: '—'
      }
    }

    if (body.mongodb === 'disconnected') {
      return {
        ...base,
        status: 'degraded',
        responseMs: elapsed,
        detail: 'MongoDB disconnected',
        uptime: '—'
      }
    }

    if (topStatus === 'healthy' || res.status === 200) {
      const extras = []
      if (body.service) extras.push(String(body.service))
      if (body.mongodb && body.mongodb !== 'connected') extras.push(`mongo: ${body.mongodb}`)
      if (body.groq_api && body.groq_api !== 'configured') extras.push(`groq: ${body.groq_api}`)

      return {
        ...base,
        status: 'online',
        responseMs: elapsed,
        detail: extras.length ? extras.join(' · ') : 'OK',
        uptime: `${elapsed}ms`
      }
    }

    return {
      ...base,
      status: 'online',
      responseMs: elapsed,
      detail: 'OK',
      uptime: `${elapsed}ms`
    }
  } catch (e) {
    const aborted = e.code === 'ECONNABORTED' || e.message?.includes('timeout')
    return {
      ...base,
      status: 'offline',
      detail: aborted
        ? `No response (${timeoutMs}ms)`
        : e.code === 'ECONNREFUSED'
          ? 'Connection refused (service not running?)'
          : (e.message || 'Unreachable'),
      uptime: '—'
    }
  }
}

function buildServiceList() {
  const port = process.env.PORT || 5000
  const authBase =
    process.env.HEALTH_AUTH_BASE_URL || `http://127.0.0.1:${port}`

  return [
    {
      name: 'Authentication Service',
      healthUrl: `${authBase.replace(/\/$/, '')}/api/health`
    },
    {
      name: 'Roadmap API',
      healthUrl: process.env.HEALTH_ROADMAP_URL || 'http://127.0.0.1:8000/health'
    },
    {
      name: 'Chatbot Service',
      healthUrl: process.env.HEALTH_CHATBOT_URL || 'http://127.0.0.1:8004/health'
    },
    {
      name: 'Resume Parser',
      healthUrl: process.env.HEALTH_RESUME_PARSER_URL || 'http://127.0.0.1:8007/health'
    }
  ]
}

async function probeAllServices() {
  const targets = buildServiceList()
  return Promise.all(targets.map((t) => probeService(t)))
}

module.exports = {
  probeService,
  probeAllServices,
  buildServiceList
}
