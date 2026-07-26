import { useEffect, useState } from 'react'
import { horsesApi } from '../api/endpoints'
import {
  EmptyState,
  Modal,
  PageHeader,
  Spinner,
  StatusBadge,
} from '../components/ui'

const STATUSES = ['active', 'injured', 'resting', 'retired']

const EMPTY = {
  name: '',
  breed: '',
  sex: 'mare',
  birth_year: '',
  owner: '',
  barn: '',
  discipline: '',
  status: 'active',
  tags: '',
  notes: '',
}

export default function Horses() {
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
      setItems(await horsesApi.list({ q: q || undefined }))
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

  const openEdit = (h) => {
    setEditing(h)
    setForm({
      ...h,
      birth_year: h.birth_year ?? '',
      tags: (h.tags || []).join(', '),
    })
    setError('')
    setModalOpen(true)
  }

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    const payload = {
      ...form,
      birth_year: form.birth_year ? Number(form.birth_year) : null,
      tags: form.tags
        ? form.tags.split(',').map((t) => t.trim()).filter(Boolean)
        : [],
    }
    try {
      if (editing) await horsesApi.update(editing.id, payload)
      else await horsesApi.create(payload)
      setModalOpen(false)
      load(query)
    } catch (err) {
      setError(err.response?.data?.detail || 'Save failed.')
    }
  }

  const remove = async (h) => {
    if (!window.confirm(`Delete "${h.name}" and all its images & training records?`)) return
    await horsesApi.remove(h.id)
    load(query)
  }

  const age = (year) => (year ? `${new Date().getFullYear() - year} yr` : '—')

  return (
    <div>
      <PageHeader
        title="Horses"
        subtitle="Registry of monitored horses"
        actions={
          <button className="btn btn-primary" onClick={openCreate}>
            + New horse
          </button>
        }
      />

      <div className="toolbar">
        <input
          className="search"
          placeholder="Search by name, owner, barn, tag…"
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
          <EmptyState message="No horses yet." />
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Breed / Sex</th>
                <th>Age</th>
                <th>Owner / Barn</th>
                <th>Discipline</th>
                <th>Images</th>
                <th>Status</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {items.map((h) => (
                <tr key={h.id}>
                  <td>
                    <div className="cell-strong">{h.name}</div>
                    <div className="tag-row">
                      {(h.tags || []).map((t) => (
                        <span key={t} className="tag">{t}</span>
                      ))}
                    </div>
                  </td>
                  <td>{[h.breed, h.sex].filter(Boolean).join(' · ') || '—'}</td>
                  <td>{age(h.birth_year)}</td>
                  <td>
                    <div>{h.owner || '—'}</div>
                    <div className="cell-sub">{h.barn}</div>
                  </td>
                  <td>{h.discipline || '—'}</td>
                  <td>{h.image_count}</td>
                  <td><StatusBadge status={h.status} /></td>
                  <td className="row-actions">
                    <button className="link-btn" onClick={() => openEdit(h)}>Edit</button>
                    <button className="link-btn danger" onClick={() => remove(h)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {modalOpen && (
        <Modal
          title={editing ? 'Edit horse' : 'New horse'}
          onClose={() => setModalOpen(false)}
        >
          <form onSubmit={submit} className="form-grid">
            {error && <div className="alert alert-error">{error}</div>}
            <div className="field-row">
              <label className="field">
                <span>Name</span>
                <input required value={form.name}
                  onChange={(e) => setForm({ ...form, name: e.target.value })} />
              </label>
              <label className="field">
                <span>Breed</span>
                <input value={form.breed}
                  onChange={(e) => setForm({ ...form, breed: e.target.value })} />
              </label>
            </div>
            <div className="field-row">
              <label className="field">
                <span>Sex</span>
                <select value={form.sex}
                  onChange={(e) => setForm({ ...form, sex: e.target.value })}>
                  <option value="mare">mare</option>
                  <option value="stallion">stallion</option>
                  <option value="gelding">gelding</option>
                </select>
              </label>
              <label className="field">
                <span>Birth year</span>
                <input type="number" value={form.birth_year}
                  onChange={(e) => setForm({ ...form, birth_year: e.target.value })} />
              </label>
              <label className="field">
                <span>Status</span>
                <select value={form.status}
                  onChange={(e) => setForm({ ...form, status: e.target.value })}>
                  {STATUSES.map((s) => <option key={s} value={s}>{s}</option>)}
                </select>
              </label>
            </div>
            <div className="field-row">
              <label className="field">
                <span>Owner</span>
                <input value={form.owner}
                  onChange={(e) => setForm({ ...form, owner: e.target.value })} />
              </label>
              <label className="field">
                <span>Barn</span>
                <input value={form.barn}
                  onChange={(e) => setForm({ ...form, barn: e.target.value })} />
              </label>
              <label className="field">
                <span>Discipline</span>
                <input value={form.discipline}
                  onChange={(e) => setForm({ ...form, discipline: e.target.value })} />
              </label>
            </div>
            <label className="field">
              <span>Tags (comma separated)</span>
              <input value={form.tags}
                onChange={(e) => setForm({ ...form, tags: e.target.value })} />
            </label>
            <label className="field">
              <span>Notes</span>
              <textarea rows={2} value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })} />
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
