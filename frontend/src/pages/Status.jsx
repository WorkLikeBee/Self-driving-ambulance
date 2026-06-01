import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { io } from 'socket.io-client'
import { useAuth } from '../context/AuthContext'
import api from '../api'

const STATE_META = {
  idle:       { label: 'Idle',        color: '#718096', bg: '#f7fafc', icon: '🟡' },
  dispatched: { label: 'Dispatched',  color: '#d69e2e', bg: '#fffff0', icon: '🔔' },
  en_route:   { label: 'En Route',    color: '#3182ce', bg: '#ebf8ff', icon: '🚑' },
  arrived:    { label: 'Arrived',     color: '#38a169', bg: '#f0fff4', icon: '✅' },
  cancelled:  { label: 'Cancelled',   color: '#718096', bg: '#f7fafc', icon: '🚫' },
  error:      { label: 'Error',       color: '#e53e3e', bg: '#fff5f5', icon: '⚠️'  },
}

const STATE_DESC = {
  idle:       'Waiting for a call.',
  dispatched: 'Call received — ambulance is starting up.',
  en_route:   'Ambulance is driving to your address.',
  arrived:    'Ambulance has reached the destination.',
  cancelled:  'The call was cancelled.',
  error:      'Obstacle detected or system fault.',
}

export default function Status() {
  const { logout } = useAuth()
  const navigate = useNavigate()
  const [state, setState] = useState(null)
  const [cancelling, setCancelling] = useState(false)

  useEffect(() => {
    const socket = io(import.meta.env.VITE_API_URL)
    socket.on('ambulance_update', (data) => setState(data))
    return () => socket.disconnect()
  }, [])

  async function handleCancel() {
    setCancelling(true)
    try {
      await api.post('/cancel')
    } catch (err) {
      alert(err.response?.data?.error || 'Could not cancel')
    } finally {
      setCancelling(false)
    }
  }

  const meta = STATE_META[state?.status] ?? STATE_META.idle
  const canCancel = state?.status === 'dispatched' || state?.status === 'en_route'

  return (
    <div style={styles.page}>
      <div style={styles.card}>

        {/* Header */}
        <div style={styles.header}>
          <span style={{ fontSize: 28 }}>🚑</span>
          <h1 style={styles.title}>Ambulance Status</h1>
          <button onClick={logout} style={styles.logoutBtn}>Sign out</button>
        </div>

        {/* Status badge */}
        <div style={{ ...styles.badge, background: meta.bg, borderColor: meta.color }}>
          <span style={styles.badgeIcon}>{meta.icon}</span>
          <div>
            <div style={{ ...styles.badgeLabel, color: meta.color }}>{meta.label}</div>
            <div style={styles.badgeDesc}>{STATE_DESC[state?.status] ?? '—'}</div>
          </div>
        </div>

        {/* Details */}
        {state?.caller_name && (
          <div style={styles.detailRow}>
            <span style={styles.detailKey}>Caller</span>
            <span style={styles.detailVal}>{state.caller_name}</span>
          </div>
        )}
        {state?.address && (
          <div style={styles.detailRow}>
            <span style={styles.detailKey}>Address</span>
            <span style={styles.detailVal}>{state.address}</span>
          </div>
        )}
        {state?.updated_at && (
          <div style={styles.detailRow}>
            <span style={styles.detailKey}>Last update</span>
            <span style={styles.detailVal}>
              {new Date(state.updated_at).toLocaleTimeString()}
            </span>
          </div>
        )}

        {/* Actions */}
        <div style={styles.actions}>
          {canCancel && (
            <button onClick={handleCancel} disabled={cancelling} style={styles.cancelBtn}>
              {cancelling ? 'Cancelling…' : 'Cancel Call'}
            </button>
          )}
          <button onClick={() => navigate('/call')} style={styles.newCallBtn}>
            New Call
          </button>
        </div>

        {!state && <p style={styles.connecting}>Connecting…</p>}
      </div>
    </div>
  )
}

const styles = {
  page: {
    minHeight: '100vh',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    background: '#f0f4f8',
    fontFamily: 'system-ui, sans-serif',
  },
  card: {
    background: '#fff',
    borderRadius: 12,
    padding: '2.5rem',
    width: '100%',
    maxWidth: 440,
    boxShadow: '0 4px 24px rgba(0,0,0,0.08)',
  },
  header: {
    display: 'flex',
    alignItems: 'center',
    gap: 10,
    marginBottom: '1.5rem',
  },
  title: {
    margin: 0,
    fontSize: '1.35rem',
    color: '#1a202c',
    flexGrow: 1,
  },
  logoutBtn: {
    background: 'none',
    border: '1px solid #e2e8f0',
    borderRadius: 6,
    padding: '0.375rem 0.75rem',
    fontSize: '0.8rem',
    color: '#718096',
    cursor: 'pointer',
  },
  badge: {
    display: 'flex',
    alignItems: 'center',
    gap: 14,
    border: '2px solid',
    borderRadius: 10,
    padding: '1rem 1.25rem',
    marginBottom: '1.25rem',
  },
  badgeIcon: {
    fontSize: 36,
  },
  badgeLabel: {
    fontWeight: 700,
    fontSize: '1.1rem',
  },
  badgeDesc: {
    color: '#4a5568',
    fontSize: '0.875rem',
    marginTop: 2,
  },
  detailRow: {
    display: 'flex',
    justifyContent: 'space-between',
    padding: '0.5rem 0',
    borderBottom: '1px solid #f7fafc',
    fontSize: '0.9rem',
  },
  detailKey: {
    color: '#718096',
    fontWeight: 500,
  },
  detailVal: {
    color: '#1a202c',
    fontWeight: 600,
  },
  actions: {
    display: 'flex',
    gap: 10,
    marginTop: '1.5rem',
  },
  cancelBtn: {
    flex: 1,
    padding: '0.7rem',
    background: '#fff',
    color: '#e53e3e',
    border: '2px solid #e53e3e',
    borderRadius: 8,
    fontWeight: 600,
    fontSize: '0.95rem',
    cursor: 'pointer',
  },
  newCallBtn: {
    flex: 1,
    padding: '0.7rem',
    background: '#e53e3e',
    color: '#fff',
    border: 'none',
    borderRadius: 8,
    fontWeight: 600,
    fontSize: '0.95rem',
    cursor: 'pointer',
  },
  connecting: {
    textAlign: 'center',
    color: '#a0aec0',
    marginTop: '1rem',
    fontSize: '0.875rem',
  },
}
