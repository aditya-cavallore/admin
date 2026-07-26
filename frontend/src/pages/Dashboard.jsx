import { useEffect, useState } from 'react'
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { legLabel, statsApi } from '../api/endpoints'
import { EmptyState, PageHeader, Spinner, StatCard, StatusBadge } from '../components/ui'
import { formatCompact, formatDate } from '../hooks/format'

const COLORS = ['#6366f1', '#22c55e', '#f59e0b', '#ef4444', '#0ea5e9', '#a855f7']

export default function Dashboard() {
  const [overview, setOverview] = useState(null)
  const [recent, setRecent] = useState([])
  const [coverage, setCoverage] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    async function load() {
      try {
        const [ov, ri, cov] = await Promise.all([
          statsApi.overview(),
          statsApi.recentImages(8),
          statsApi.dailyCoverage(7),
        ])
        setOverview(ov)
        setRecent(ri)
        setCoverage(cov)
      } catch {
        setError('Failed to load dashboard data.')
      } finally {
        setLoading(false)
      }
    }
    load()
  }, [])

  if (loading) return <div className="center-pad"><Spinner /></div>
  if (error) return <EmptyState message={error} />

  const legData = Object.entries(overview.images.by_leg || {}).map(([k, v]) => ({
    name: legLabel(k),
    value: v,
  }))
  const statusData = Object.entries(overview.horses.by_status || {}).map(([name, value]) => ({
    name,
    value,
  }))
  const coverageData = coverage.map((c) => ({
    date: c.date.slice(5),
    captured: c.count,
    expected: c.expected,
  }))

  return (
    <div>
      <PageHeader title="Dashboard" subtitle="Leg-health monitoring overview" />

      <div className="stat-grid">
        <StatCard
          label="Horses monitored"
          value={overview.horses.total}
          hint={`${overview.horses.active} active · ${overview.horses.injured} injured`}
          accent="#6366f1"
        />
        <StatCard
          label="Images today"
          value={`${overview.images.today}/${overview.images.expected_today}`}
          hint={`${overview.images.coverage_pct}% daily coverage`}
          accent="#22c55e"
        />
        <StatCard
          label="Unreviewed images"
          value={overview.images.unreviewed}
          hint={`${formatCompact(overview.images.total)} captured all-time`}
          accent="#f59e0b"
        />
        <StatCard
          label="Training this week"
          value={overview.training.this_week}
          hint={`${overview.training.total} sessions all-time`}
          accent="#0ea5e9"
        />
      </div>

      <div className="card">
        <h3 className="card-title">Daily capture coverage (last 7 days)</h3>
        {coverageData.length === 0 ? (
          <EmptyState message="No capture data" />
        ) : (
          <ResponsiveContainer width="100%" height={260}>
            <AreaChart data={coverageData}>
              <defs>
                <linearGradient id="cap" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#6366f1" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" opacity={0.15} />
              <XAxis dataKey="date" tick={{ fontSize: 12 }} />
              <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Area
                type="monotone"
                dataKey="captured"
                stroke="#6366f1"
                strokeWidth={2}
                fill="url(#cap)"
                name="Captured"
              />
              <Line
                type="monotone"
                dataKey="expected"
                stroke="#94a3b8"
                strokeDasharray="5 5"
                dot={false}
                name="Expected"
              />
            </AreaChart>
          </ResponsiveContainer>
        )}
      </div>

      <div className="chart-grid">
        <div className="card">
          <h3 className="card-title">Images by leg</h3>
          {legData.length === 0 ? (
            <EmptyState message="No image data" />
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <BarChart data={legData}>
                <XAxis dataKey="name" tick={{ fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="value" radius={[6, 6, 0, 0]}>
                  {legData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        <div className="card">
          <h3 className="card-title">Horses by status</h3>
          {statusData.length === 0 ? (
            <EmptyState message="No horse data" />
          ) : (
            <ResponsiveContainer width="100%" height={240}>
              <PieChart>
                <Pie data={statusData} dataKey="value" nameKey="name" outerRadius={90}
                  label={(e) => `${e.name} (${e.value})`}>
                  {statusData.map((_, i) => (
                    <Cell key={i} fill={COLORS[i % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      <div className="card">
        <h3 className="card-title">Latest captures</h3>
        {recent.length === 0 ? (
          <EmptyState message="No recent images" />
        ) : (
          <div className="recent-strip">
            {recent.map((img) => (
              <div key={img.id} className="recent-thumb">
                {img.image_url ? (
                  <img src={img.image_url} alt={img.leg} loading="lazy" />
                ) : (
                  <div className="image-placeholder">—</div>
                )}
                <div className="recent-caption">
                  <span className="cell-strong">{img.horse_name}</span>
                  <span className="cell-sub">{legLabel(img.leg)}</span>
                  <StatusBadge status={img.session} />
                  <span className="cell-sub">{formatDate(img.captured_date)}</span>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
