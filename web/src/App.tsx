import { BrowserRouter, Routes, Route, Navigate, Link } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { useEffect, useState } from 'react'

const queryClient = new QueryClient()

function useAuth() {
  const [token, setToken] = useState<string | null>(localStorage.getItem('token'))
  const login = (t: string) => { localStorage.setItem('token', t); setToken(t) }
  const logout = () => { localStorage.removeItem('token'); setToken(null) }
  return { token, login, logout }
}

function Protected({ children }: { children: React.ReactNode }) {
  const token = localStorage.getItem('token')
  if (!token) return <Navigate to="/login" replace />
  return <>{children}</>
}

function Login() {
  const { login } = useAuth()
  const [username, setUsername] = useState('admin')
  const [password, setPassword] = useState('adminadmin')
  const [err, setErr] = useState('')
  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setErr('')
    try {
      const res = await fetch('/api/accounts/auth/login/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      })
      if (!res.ok) throw new Error('Login failed')
      const data = await res.json()
      login(data.access)
      window.location.href = '/'
    } catch (e: any) {
      setErr(e.message)
    }
  }
  return (
    <div className="min-h-screen flex items-center justify-center bg-base-200">
      <form onSubmit={onSubmit} className="card bg-base-100 w-full max-w-sm shadow p-6 space-y-4">
        <h1 className="text-2xl font-bold">Sign in</h1>
        {err && <div className="text-error">{err}</div>}
        <input className="input input-bordered w-full" placeholder="Username" value={username} onChange={e=>setUsername(e.target.value)} />
        <input className="input input-bordered w-full" placeholder="Password" type="password" value={password} onChange={e=>setPassword(e.target.value)} />
        <button className="btn btn-primary w-full" type="submit">Login</button>
      </form>
    </div>
  )
}

function Shell({ children }: { children: React.ReactNode }) {
  const [open, setOpen] = useState(true)
  const logout = () => { localStorage.removeItem('token'); window.location.href = '/login' }
  return (
    <div className="min-h-screen drawer lg:drawer-open">
      <input id="sidebar" type="checkbox" className="drawer-toggle" checked={open} onChange={()=>setOpen(!open)} />
      <div className="drawer-content flex flex-col">
        <div className="navbar bg-base-100 border-b">
          <div className="flex-1">
            <label htmlFor="sidebar" className="btn btn-ghost lg:hidden">☰</label>
            <span className="font-bold">Play School ERP</span>
          </div>
          <div className="flex-none gap-2 pr-2">
            <button className="btn btn-ghost" onClick={logout}>Logout</button>
          </div>
        </div>
        <div className="p-4">{children}</div>
      </div>
      <div className="drawer-side">
        <label htmlFor="sidebar" aria-label="close sidebar" className="drawer-overlay"></label>
        <ul className="menu bg-base-200 text-base-content min-h-full w-80 p-4">
          <li><Link to="/">Dashboard</Link></li>
          <li><Link to="/students">Students</Link></li>
          <li><Link to="/attendance">Attendance</Link></li>
          <li><Link to="/invoices">Invoices</Link></li>
          <li><Link to="/events">Events</Link></li>
          <li><Link to="/announcements">Announcements</Link></li>
        </ul>
      </div>
    </div>
  )
}

function Dashboard() {
  const [summary, setSummary] = useState<any>(null)
  const token = localStorage.getItem('token')
  useEffect(() => {
    ;(async () => {
      const res = await fetch('/api/summary/', { headers: { Authorization: `Bearer ${token}` } })
      if (res.ok) setSummary(await res.json())
    })()
  }, [])
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
      {summary ? (
        <>
          <div className="stat bg-base-100 shadow"><div className="stat-title">Students</div><div className="stat-value">{summary.students}</div></div>
          <div className="stat bg-base-100 shadow"><div className="stat-title">Classrooms</div><div className="stat-value">{summary.classrooms}</div></div>
          <div className="stat bg-base-100 shadow"><div className="stat-title">Unpaid invoices</div><div className="stat-value">{summary.unpaid_invoices}</div></div>
          <div className="stat bg-base-100 shadow"><div className="stat-title">Events</div><div className="stat-value">{summary.events}</div></div>
        </>
      ) : (<div>Loading...</div>)}
    </div>
  )
}

function Placeholder({ title }: { title: string }) {
  return <div className="card bg-base-100 p-6 shadow"><h2 className="text-xl font-semibold">{title}</h2><div className="opacity-70">Coming soon…</div></div>
}

export default function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<Protected><Shell><Dashboard /></Shell></Protected>} />
          <Route path="/students" element={<Protected><Shell><Placeholder title="Students" /></Shell></Protected>} />
          <Route path="/attendance" element={<Protected><Shell><Placeholder title="Attendance" /></Shell></Protected>} />
          <Route path="/invoices" element={<Protected><Shell><Placeholder title="Invoices" /></Shell></Protected>} />
          <Route path="/events" element={<Protected><Shell><Placeholder title="Events" /></Shell></Protected>} />
          <Route path="/announcements" element={<Protected><Shell><Placeholder title="Announcements" /></Shell></Protected>} />
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}
