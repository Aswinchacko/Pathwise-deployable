(function () {
  function meta(name, fallback) {
    var el = document.querySelector('meta[name="' + name + '"]')
    if (!el || !el.getAttribute('content')) return fallback
    return String(el.getAttribute('content')).trim()
  }
  window.PATHWISE_APP_ORIGIN = meta('pathwise-app-origin', 'http://localhost:5173').replace(/\/$/, '')
  window.PATHWISE_API_ORIGIN = meta('pathwise-api-origin', 'http://localhost').replace(/\/$/, '')
})()
