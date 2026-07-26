export function PageHeader({ title, subtitle, actions }) {
  return (
    <div className="page-header">
      <div>
        <h1>{title}</h1>
        {subtitle && <p className="page-subtitle">{subtitle}</p>}
      </div>
      {actions && <div className="page-actions">{actions}</div>}
    </div>
  )
}

export function StatCard({ label, value, hint, accent }) {
  return (
    <div className="stat-card" style={accent ? { borderTopColor: accent } : undefined}>
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      {hint && <div className="stat-hint">{hint}</div>}
    </div>
  )
}

const STATUS_COLORS = {
  active: 'green',
  reviewed: 'green',
  resting: 'blue',
  morning: 'amber',
  evening: 'blue',
  injured: 'red',
  retired: 'gray',
  archived: 'gray',
  pending: 'amber',
  low: 'gray',
  medium: 'blue',
  high: 'red',
}

export function StatusBadge({ status }) {
  const tone = STATUS_COLORS[status] || 'gray'
  return <span className={`badge badge-${tone}`}>{status}</span>
}

export function Modal({ title, onClose, children }) {
  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h2>{title}</h2>
          <button className="icon-btn" onClick={onClose} aria-label="Close">
            ✕
          </button>
        </div>
        <div className="modal-body">{children}</div>
      </div>
    </div>
  )
}

export function EmptyState({ message }) {
  return <div className="empty-state">{message}</div>
}

export function Spinner() {
  return <div className="spinner" aria-label="loading" />
}
