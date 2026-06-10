/**
 * useRealtime.js — Frappe Socket.IO integration
 *
 * Central composable for all real-time events in the hospital app.
 * Connects to Frappe's built-in Socket.IO server on port 9001.
 *
 * Usage in components:
 *   import { realtime } from '@/composables/useRealtime'
 *
 *   onMounted(() => {
 *     realtime.on('stock_update', (data) => {
 *       console.log('Stock changed:', data)
 *     })
 *   })
 *
 *   onUnmounted(() => {
 *     realtime.off('stock_update')
 *   })
 */
import { io } from 'socket.io-client'
import { ref, reactive } from 'vue'

// ─── Connection state (reactive — UI can display) ───
export const realtimeStatus = reactive({
  connected: false,
  connecting: false,
  reconnectAttempts: 0,
  lastError: null,
})

// ─── Socket.IO URL ───
// Connect to SAME origin — Vite proxies /socket.io to hospital.local:9001
// This ensures cookies (sid) are sent correctly without CORS issues
const SOCKETIO_URL = window.location.origin

let socket = null
const eventHandlers = new Map()  // event name → array of callbacks

/**
 * Connect to Frappe Socket.IO server.
 * Uses Frappe's session cookies for auth (sent automatically with withCredentials).
 */
function connect() {
  if (socket && socket.connected) {
    console.log('[Realtime] Already connected')
    return socket
  }

  realtimeStatus.connecting = true

  socket = io(SOCKETIO_URL, {
    withCredentials: true,
    transports: ['websocket', 'polling'],
    reconnection: true,
    reconnectionDelay: 1000,
    reconnectionDelayMax: 5000,
    reconnectionAttempts: Infinity,
    path: '/socket.io',          // explicit path (Vite proxies this)
  })

  // ─── Lifecycle events ───
  socket.on('connect', () => {
    realtimeStatus.connected = true
    realtimeStatus.connecting = false
    realtimeStatus.reconnectAttempts = 0
    realtimeStatus.lastError = null
    console.log('[Realtime] ✅ Connected to Frappe Socket.IO')
  })

  socket.on('disconnect', (reason) => {
    realtimeStatus.connected = false
    console.warn('[Realtime] ⚠ Disconnected:', reason)
  })

  socket.on('connect_error', (err) => {
    realtimeStatus.connected = false
    realtimeStatus.lastError = err.message
    console.error('[Realtime] ❌ Connect error:', err.message)
  })

  socket.on('reconnect_attempt', (n) => {
    realtimeStatus.reconnectAttempts = n
    console.log(`[Realtime] 🔄 Reconnect attempt #${n}`)
  })

  // ─── Re-register all handlers on reconnect ───
  socket.on('connect', () => {
    eventHandlers.forEach((callbacks, event) => {
      callbacks.forEach(cb => socket.on(event, cb))
    })
  })

  return socket
}

/**
 * Disconnect cleanly.
 */
function disconnect() {
  if (socket) {
    socket.disconnect()
    socket = null
    realtimeStatus.connected = false
    console.log('[Realtime] Disconnected by client')
  }
}

/**
 * Subscribe to a real-time event.
 * @param {string} event - Event name (e.g., "stock_update")
 * @param {Function} callback - Function to call when event arrives
 */
function on(event, callback) {
  if (!eventHandlers.has(event)) {
    eventHandlers.set(event, [])
  }
  eventHandlers.get(event).push(callback)

  if (socket) {
    socket.on(event, callback)
  }
}

/**
 * Unsubscribe from an event (all handlers OR specific one).
 */
function off(event, callback = null) {
  if (callback) {
    // Remove specific handler
    const handlers = eventHandlers.get(event) || []
    const idx = handlers.indexOf(callback)
    if (idx >= 0) handlers.splice(idx, 1)
    if (socket) socket.off(event, callback)
  } else {
    // Remove all handlers for this event
    eventHandlers.delete(event)
    if (socket) socket.off(event)
  }
}

/**
 * Emit an event to server (rarely used — most events come FROM backend).
 */
function emit(event, data) {
  if (socket && socket.connected) {
    socket.emit(event, data)
  } else {
    console.warn('[Realtime] Cannot emit — not connected')
  }
}

// ─── Exported API ───
export const realtime = {
  connect,
  disconnect,
  on,
  off,
  emit,
  get socket() { return socket },
  get isConnected() { return socket?.connected || false },
}

export default realtime
