import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import api from '../api'

export default function CallForm() {
  const { logout } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({ caller_name: '', address: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  function handleChange(e) {
    setForm((f) => ({ ...f, [e.target.name]: e.target.value }))
  }

  async function handleSubmit(e) {
    e.preventDefault()
    setError('')
    setLoading(true)
    try {
      await api.post('/call', form)
      navigate('/status')
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to dispatch ambulance')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={styles.page}>
      <div style={styles.card}>
        <div style={styles.header}>
          <span style={styles.logo}>🚑</span>
          <div>
            <h1 style={styles.title}>Request Ambulance</h1>
            <p style={styles.subtitle}>Fill in the details below</p>
          </div>
          <button onClick={logout} style={styles.logoutBtn} title="Sign out">
            Sign out
          </button>
        </div>

        <form onSubmit={handleSubmit} style={styles.form}>
          <div style={styles.field}>
            <label style={styles.label}>Your Name</label>
            <input
              name="caller_name"
              type="text"
              value={form.caller_name}
              onChange={handleChange}
              required
              autoFocus
              style={styles.input}
              placeholder="e.g. John Smith"
            />
          </div>

          <div style={styles.field}>
            <label style={styles.label}>Pickup Address</label>
            <input
              name="address"
              type="text"
              value={form.address}
              onChange={handleChange}
              required
              style={styles.input}
              placeholder="e.g. 123 Main St, City"
            />
          </div>

          {error && <p style={styles.error}>{error}</p>}

          <button type="submit" disabled={loading} style={styles.button}>
            {loading ? 'Dispatching…' : '🚨 Call Ambulance'}
          </button>
        </form>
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
    gap: 12,
    marginBottom: '1.75rem',
  },
  logo: {
    fontSize: 40,
  },
  title: {
    margin: 0,
    fontSize: '1.35rem',
    color: '#1a202c',
  },
  subtitle: {
    margin: '2px 0 0',
    color: '#718096',
    fontSize: '0.875rem',
  },
  logoutBtn: {
    marginLeft: 'auto',
    background: 'none',
    border: '1px solid #e2e8f0',
    borderRadius: 6,
    padding: '0.375rem 0.75rem',
    fontSize: '0.8rem',
    color: '#718096',
    cursor: 'pointer',
  },
  form: {
    display: 'flex',
    flexDirection: 'column',
    gap: 16,
  },
  field: {
    display: 'flex',
    flexDirection: 'column',
    gap: 6,
  },
  label: {
    fontSize: '0.875rem',
    fontWeight: 600,
    color: '#4a5568',
  },
  input: {
    padding: '0.625rem 0.875rem',
    border: '1px solid #e2e8f0',
    borderRadius: 8,
    fontSize: '1rem',
    outline: 'none',
  },
  error: {
    color: '#e53e3e',
    fontSize: '0.875rem',
    margin: 0,
  },
  button: {
    marginTop: 8,
    padding: '0.75rem',
    background: '#e53e3e',
    color: '#fff',
    border: 'none',
    borderRadius: 8,
    fontSize: '1rem',
    fontWeight: 600,
    cursor: 'pointer',
  },
}
