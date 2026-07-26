import { useEffect, useState } from 'react'
import { horsesApi, trainingApi } from '../api/endpoints'
import {
  EmptyState,
  Modal,
  PageHeader,
  Spinner,
  StatusBadge,
} from '../components/ui'
import { formatDate } from '../hooks/format'

const today = () => new Date().toISOString().slice(0, 10)
const INTENSITIES = ['low', 'medium', 'high']

const EMPTY = {
  horse_id: '',
  date: today(),
  activity: 'flatwork',
  duration_min: 45,
  intensity: 'medium',
  trainer: '',
  notes: '',
}

export default function Training() {
  const [horses, setHorses] = useState([])
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [horseFilter, setHorseFilter] = useState('')
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState(null)
  const [form, setForm] = useState(EMPTY)
  const [error, setError] = useState('')

  const load = async () => {
    setLoading(true)
    try {
      setItems(await trainingApi.list({ horse_id: horseFilter || undefined }))
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    horsesApi.list().then(setHorses)
  }, [])

  useEffect(() => {
    load()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [horseFilter])

  const openCreate = () => {
    setEditing(null)
    setForm({ ...EMPTY, horse_id: horses[0]?.id || '' })
    setError('')
    setModalOpen(true)
  }

  const openEdit = (s) => {
    setEditing(s)
    setForm({ ...s })
    setError('')
    setModalOpen(true)
  }

  const submit = async (e) => {
    e.preventDefault()
    setError('')
    if (!form.horse_id) {
      setError('Please select a horse.')
      return
    }
    const payload = { ...form, duration_min: Number(form.duration_min) || 0 }
    try {
      if (editing) await trainingApi.update(editing.id, payload)
      else await trainingApi.create(payload)
      setModalOpen(false)
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Save failed.')
    }
  }

  const remove = async (s) => {
    if (!window.confirm('Delete this training session?')) return
    await trainingApi.remove(s.id)
    load()
  }

  return (
    <div>
      <PageHeader
        title="Training Sessions"
        subtitle="Daily training log per horse"
        actions={
          <button className="btn btn-primary" onClick={openCreate}>
            + Log session
          </button>
        }
      />

      <div className="toolbar">
        <select value={horseFilter} onChange={(e) => setHorseFilter(e.target.value)}>
          <option value="">All horses</option>
          {horses.map((h) => <option key={h.id} value={h.id}>{h.name}</option>)}
        </select>
      </div>

      <div className="card">
        {loading ? (
          <div className="center-pad"><Spinner /></div>
        ) : items.length === 0 ? (
          <EmptyState message="No training sessions logged." />
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Horse</th>
                <th>Activity</th>
                <th>Duration</th>
                <th>Intensity</th>
                <th>Trainer</th>
                <th></th>
              </tr>
            </thead>
            <tbody>
              {items.map((s) => (
                <tr key={s.id}>
                  <td>{formatDate(s.date)}</td>
                  <td className="cell-strong">{s.horse_name}</td>
                  <td>
                    {s.activity || '—'}
                    {s.notes && <div className="cell-sub">{s.notes}</div>}
                  </td>
                  <td>{s.duration_min ? `${s.duration_min} min` : '—'}</td>
                  <td><StatusBadge status={s.intensity} /></td>
                  <td>{s.trainer || '—'}</td>
                  <td className="row-actions">
                    <button className="link-btn" onClick={() => openEdit(s)}>Edit</button>
                    <button className="link-btn danger" onClick={() => remove(s)}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>

      {modalOpen && (
        <Modal
          title={editing ? 'Edit session' : 'Log training session'}
          onClose={() => setModalOpen(false)}
        >
          <form onSubmit={submit} className="form-grid">
            {error && <div className="alert alert-error">{error}</div>}
            <label className="field">
              <span>Horse</span>
              <select required value={form.horse_id} disabled={!!editing}
                onChange={(e) => setForm({ ...form, horse_id: e.target.value })}>
                <option value="">Select a horse…</option>
                {horses.map((h) => <option key={h.id} value={h.id}>{h.name}</option>)}
              </select>
            </label>
            <div className="field-row">
              <label className="field">
                <span>Date</span>
                <input type="date" required value={form.date}
                  onChange={(e) => setForm({ ...form, date: e.target.value })} />
              </label>
              <label className="field">
                <span>Activity</span>
                <input value={form.activity}
                  onChange={(e) => setForm({ ...form, activity: e.target.value })} />
              </label>
            </div>
            <div className="field-row">
              <label className="field">
                <span>Duration (min)</span>
                <input type="number" value={form.duration_min}
                  onChange={(e) => setForm({ ...form, duration_min: e.target.value })} />
              </label>
              <label className="field">
                <span>Intensity</span>
                <select value={form.intensity}
                  onChange={(e) => setForm({ ...form, intensity: e.target.value })}>
                  {INTENSITIES.map((i) => <option key={i} value={i}>{i}</option>)}
                </select>
              </label>
              <label className="field">
                <span>Trainer</span>
                <input value={form.trainer}
                  onChange={(e) => setForm({ ...form, trainer: e.target.value })} />
              </label>
            </div>
            <label className="field">
              <span>Notes</span>
              <textarea rows={2} value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })} />
            </label>
            <div className="modal-actions">
              <button type="button" className="btn btn-ghost" onClick={() => setModalOpen(false)}>
                Cancel
              </button>
              <button className="btn btn-primary">{editing ? 'Save' : 'Log'}</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  )
}
