import { useEffect, useMemo, useState } from 'react'
import {
  LEGS,
  SESSIONS,
  horsesApi,
  imagesApi,
  legLabel,
} from '../api/endpoints'
import {
  EmptyState,
  Modal,
  PageHeader,
  Spinner,
  StatusBadge,
} from '../components/ui'
import { formatDate } from '../hooks/format'

const today = () => new Date().toISOString().slice(0, 10)

const EMPTY = {
  horse_id: '',
  captured_date: today(),
  session: 'morning',
  leg: 'front_left',
  image_url: '',
  captured_by: '',
  reviewed: false,
  review_notes: '',
}

export default function LegImages() {
  const [horses, setHorses] = useState([])
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({
    horse_id: '',
    captured_date: '',
    session: '',
    leg: '',
    reviewed: '',
  })
  const [modalOpen, setModalOpen] = useState(false)
  const [form, setForm] = useState(EMPTY)
  const [error, setError] = useState('')

  const horseName = useMemo(() => {
    const map = {}
    horses.forEach((h) => (map[h.id] = h.name))
    return map
  }, [horses])

  const load = async () => {
    setLoading(true)
    try {
      const params = {}
      if (filters.horse_id) params.horse_id = filters.horse_id
      if (filters.captured_date) params.captured_date = filters.captured_date
      if (filters.session) params.session = filters.session
      if (filters.leg) params.leg = filters.leg
      if (filters.reviewed !== '') params.reviewed = filters.reviewed
      setItems(await imagesApi.list(params))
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
  }, [filters])

  const openCreate = () => {
    setForm({ ...EMPTY, horse_id: horses[0]?.id || '' })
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
    try {
      await imagesApi.create(form)
      setModalOpen(false)
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Save failed.')
    }
  }

  const toggleReviewed = async (img) => {
    const updated = await imagesApi.update(img.id, { reviewed: !img.reviewed })
    setItems((prev) => prev.map((i) => (i.id === img.id ? updated : i)))
  }

  const remove = async (img) => {
    if (!window.confirm('Delete this image?')) return
    await imagesApi.remove(img.id)
    setItems((prev) => prev.filter((i) => i.id !== img.id))
  }

  const setFilter = (k, v) => setFilters((f) => ({ ...f, [k]: v }))

  return (
    <div>
      <PageHeader
        title="Leg Images"
        subtitle="4 legs × morning & evening = 8 captures per horse per day"
        actions={
          <button className="btn btn-primary" onClick={openCreate}>
            + Add image
          </button>
        }
      />

      <div className="toolbar wrap">
        <select value={filters.horse_id} onChange={(e) => setFilter('horse_id', e.target.value)}>
          <option value="">All horses</option>
          {horses.map((h) => (
            <option key={h.id} value={h.id}>{h.name}</option>
          ))}
        </select>
        <input
          type="date"
          value={filters.captured_date}
          onChange={(e) => setFilter('captured_date', e.target.value)}
        />
        <select value={filters.session} onChange={(e) => setFilter('session', e.target.value)}>
          <option value="">All sessions</option>
          {SESSIONS.map((s) => <option key={s.value} value={s.value}>{s.label}</option>)}
        </select>
        <select value={filters.leg} onChange={(e) => setFilter('leg', e.target.value)}>
          <option value="">All legs</option>
          {LEGS.map((l) => <option key={l.value} value={l.value}>{l.label}</option>)}
        </select>
        <select value={filters.reviewed} onChange={(e) => setFilter('reviewed', e.target.value)}>
          <option value="">Any review state</option>
          <option value="true">Reviewed</option>
          <option value="false">Unreviewed</option>
        </select>
        {(filters.horse_id || filters.captured_date || filters.session || filters.leg || filters.reviewed !== '') && (
          <button
            className="btn btn-ghost"
            onClick={() => setFilters({ horse_id: '', captured_date: '', session: '', leg: '', reviewed: '' })}
          >
            Clear
          </button>
        )}
      </div>

      {loading ? (
        <div className="center-pad"><Spinner /></div>
      ) : items.length === 0 ? (
        <div className="card"><EmptyState message="No images match these filters." /></div>
      ) : (
        <div className="image-grid">
          {items.map((img) => (
            <div key={img.id} className="image-card">
              <div className="image-thumb">
                {img.image_url ? (
                  <img src={img.image_url} alt={`${img.horse_name} ${img.leg}`} loading="lazy" />
                ) : (
                  <div className="image-placeholder">no image</div>
                )}
                <span className="image-session">
                  <StatusBadge status={img.session} />
                </span>
              </div>
              <div className="image-meta">
                <div className="cell-strong">{img.horse_name || horseName[img.horse_id] || 'Unknown'}</div>
                <div className="cell-sub">
                  {legLabel(img.leg)} · {formatDate(img.captured_date)}
                </div>
                {img.review_notes && <div className="cell-sub note">📝 {img.review_notes}</div>}
                <div className="image-actions">
                  <label className="review-toggle">
                    <input
                      type="checkbox"
                      checked={img.reviewed}
                      onChange={() => toggleReviewed(img)}
                    />
                    Reviewed
                  </label>
                  <button className="link-btn danger" onClick={() => remove(img)}>Delete</button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}

      {modalOpen && (
        <Modal title="Add leg image" onClose={() => setModalOpen(false)}>
          <form onSubmit={submit} className="form-grid">
            {error && <div className="alert alert-error">{error}</div>}
            <label className="field">
              <span>Horse</span>
              <select required value={form.horse_id}
                onChange={(e) => setForm({ ...form, horse_id: e.target.value })}>
                <option value="">Select a horse…</option>
                {horses.map((h) => <option key={h.id} value={h.id}>{h.name}</option>)}
              </select>
            </label>
            <div className="field-row">
              <label className="field">
                <span>Date</span>
                <input type="date" required value={form.captured_date}
                  onChange={(e) => setForm({ ...form, captured_date: e.target.value })} />
              </label>
              <label className="field">
                <span>Session</span>
                <select value={form.session}
                  onChange={(e) => setForm({ ...form, session: e.target.value })}>
                  {SESSIONS.map((s) => <option key={s.value} value={s.value}>{s.label}</option>)}
                </select>
              </label>
              <label className="field">
                <span>Leg</span>
                <select value={form.leg}
                  onChange={(e) => setForm({ ...form, leg: e.target.value })}>
                  {LEGS.map((l) => <option key={l.value} value={l.value}>{l.label}</option>)}
                </select>
              </label>
            </div>
            <label className="field">
              <span>Image URL</span>
              <input placeholder="https://…" value={form.image_url}
                onChange={(e) => setForm({ ...form, image_url: e.target.value })} />
            </label>
            <div className="field-row">
              <label className="field">
                <span>Captured by</span>
                <input value={form.captured_by}
                  onChange={(e) => setForm({ ...form, captured_by: e.target.value })} />
              </label>
              <label className="field checkbox-field">
                <span>Reviewed</span>
                <input type="checkbox" checked={form.reviewed}
                  onChange={(e) => setForm({ ...form, reviewed: e.target.checked })} />
              </label>
            </div>
            <label className="field">
              <span>Review notes</span>
              <input value={form.review_notes}
                onChange={(e) => setForm({ ...form, review_notes: e.target.value })} />
            </label>
            <div className="modal-actions">
              <button type="button" className="btn btn-ghost" onClick={() => setModalOpen(false)}>
                Cancel
              </button>
              <button className="btn btn-primary">Add</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  )
}
