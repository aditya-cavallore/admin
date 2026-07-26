import { useEffect, useState } from 'react'
import { usersApi } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import {
  EmptyState,
  Modal,
  PageHeader,
  Spinner,
  StatusBadge,
} from '../components/ui'
import { formatDate } from '../hooks/format'

const ROLES = ['admin', 'developer', 'data_engineer', 'viewer']

const EMPTY = { email: '', full_name: '', role: 'viewer', password: '', is_active: true }

export default function Users() {
  const { user: me } = useAuth()
  const isAdmin = me?.role === 'admin'
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [query, setQuery] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(EMPTY)
  const [error, setError] = useState('')

  const load = async (q = '') => {
    setLoading(true)
    try {
      setItems(await usersApi.list(q || undefined))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const openCreate = () => {
    setEditing(null)
    setForm(EMPTY)
    setError('')
    setModalOpen(true)
  }

  const openEdit = (u) => {
    setEditing(u)
    setForm({ ...u, password: '' })
    setError('')
    setModalOpen(true)
  }

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    try {
      if (editing) {
        const payload = {
          full_name: form.full_name,
          role: form.role,
          is_active: form.is_active,
        }
        if (form.password) payload.password = form.password
        await usersApi.update(editing.id, payload)
      } else {
        await usersApi.create(form)
      }
      setModalOpen(false)
      load(query)
    } catch (err) {
      setError(err.response?.data?.detail || 'Save failed.')
    }
  }

  const remove = async (u) => {
    if (!window.confirm(`Delete user "${u.email}"?`)) return
    try {
      await usersApi.remove(u.id)
      load(query)
    } catch (err) {
      window.alert(err.response?.data?.detail || 'Delete failed.')
    }
  }

  return (
    <div>
      <PageHeader
        title="Users"
        subtitle="Manage team access & roles"
        actions={
          isAdmin && (
            <button className="btn btn-primary" onClick={openCreate}>
              + New user
            </button>
          )
        }
      />

      <div className="toolbar">
        <input
          className="search"
          placeholder="Search users…"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          onKeyDown={(e) => e.key === 'Enter' && load(query)}
        />
        <button className="btn btn-ghost" onClick={() => load(query)}>
          Search
        </button>
      </div>

      <div className="card">
        {loading ? (
          <div className="center-pad"><Spinner /></div>
        ) : items.length === 0 ? (
          <EmptyState message="No users found." />
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
                <th>Status</th>
                <th>Created</th>
                {isAdmin && <th></th>}
              </tr>
            </thead>
            <tbody>
              {items.map((u) => (
                <tr key={u.id}>
                  <td className="cell-strong">{u.full_name || '—'}</td>
                  <td>{u.email}</td>
                  <td><span className="tag">{u.role?.replace('_', ' ')}</span></td>
                  <td><StatusBadge status={u.is_active ? 'active' : 'archived'} /></td>
                  <td>{formatDate(u.created_at)}</td>
                  {isAdmin && (
                    <td className="row-actions">
                      <button className="link-btn" onClick={() => openEdit(u)}>Edit</button>
                      {u.id !== me.id && (
                        <button className="link-btn danger" onClick={() => remove(u)}>Delete</button>
                      )}
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {modalOpen && (
        <Modal
          title={editing ? 'Edit user' : 'New user'}
          onClose={() => setModalOpen(false)}
        >
          <form onSubmit={submit} className="form-grid">
            {error && <div className="alert alert-error">{error}</div>}
            <label className="field">
              <span>Email</span>
              <input type="email" required disabled={!!editing} value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })} />
            </label>
            <label className="field">
              <span>Full name</span>
              <input value={form.full_name}
                onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
            </label>
            <div className="field-row">
              <label className="field">
                <span>Role</span>
                <select value={form.role}
                  onChange={(e) => setForm({ ...form, role: e.target.value })}>
                  {ROLES.map((r) => (
                    <option key={r} value={r}>{r.replace('_', ' ')}</option>
                  ))}
                </select>
              </label>
              <label className="field checkbox-field">
                <span>Active</span>
                <input type="checkbox" checked={form.is_active}
                  onChange={(e) => setForm({ ...form, is_active: e.target.checked })} />
              </label>
            </div>
            <label className="field">
              <span>{editing ? 'New password (leave blank to keep)' : 'Password'}</span>
              <input type="password" required={!editing} value={form.password}
                onChange={(e) => setForm({ ...form, password: e.target.value })} />
            </label>
            <div className="modal-actions">
              <button type="button" className="btn btn-ghost" onClick={() => setModalOpen(false)}>
                Cancel
              </button>
              <button className="btn btn-primary">{editing ? 'Save' : 'Create'}</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  )
}
