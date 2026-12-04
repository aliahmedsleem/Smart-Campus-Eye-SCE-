import { useEffect, useState } from 'react';
import { Activity, ArrowUpRight, Bell, Camera, CheckCircle2, ChevronDown, CircleHelp, Clock3, Eye, Fingerprint, LayoutDashboard, LockKeyhole, Menu, ScanFace, Search, Settings2, Shield, ShieldAlert, Users, Video, X } from 'lucide-react';

type Summary = {
  enrolled_students: number;
  connected_cameras: number;
  access_events_today: number;
  pending_reviews: number;
  live_data: boolean;
};
const INITIAL: Summary = { enrolled_students: 0, connected_cameras: 0, access_events_today: 0, pending_reviews: 0, live_data: false };
const MENU = [
  { label: 'Overview', icon: LayoutDashboard },
  { label: 'Live Monitoring', icon: Video },
  { label: 'Student Directory', icon: Users },
  { label: 'Access Control', icon: LockKeyhole },
  { label: 'Security Alerts', icon: ShieldAlert },
  { label: 'System Settings', icon: Settings2 },
];
const FEATURE_INFO: Record<string, string> = {
  'Live Monitoring': 'Camera connectivity and live video processing will appear here once the authorized devices are configured.',
  'Student Directory': 'Student profiles and voluntary face enrollment will be available after database and authentication integration.',
  'Access Control': 'This module will require explicit access policies, independent approval and verified identity checks.',
  'Security Alerts': 'Verified security incidents and manual-review items will appear here; unknown faces are not automatically threats.',
  'System Settings': 'Camera, retention, role and AI model settings will be configured here.',
};
function App() {
  const [active, setActive] = useState('Overview');
  const [summary, setSummary] = useState<Summary>(INITIAL);
  const [apiStatus, setApiStatus] = useState<'connecting' | 'connected' | 'offline'>('connecting');
  const [mobileMenu, setMobileMenu] = useState(false);
  const [filter, setFilter] = useState('');
  useEffect(() => {
    const controller = new AbortController();
    fetch('/api/dashboard/summary', { signal: controller.signal })
      .then((r) => { if (!r.ok) throw Error('API unavailable'); return r.json(); })
      .then((data: Summary) => { setSummary(data); setApiStatus('connected'); })
      .catch((error: unknown) => { if ((error as Error).name !== 'AbortError') setApiStatus('offline'); });
    return () => controller.abort();
  }, []);
  const cards = [
    { label: 'Enrolled Students', value: summary.enrolled_students, icon: Users, detail: 'Consented enrollments only' },
    { label: 'Connected Cameras', value: summary.connected_cameras, icon: Camera, detail: 'No active camera feeds' },
    { label: 'Access Events Today', value: summary.access_events_today, icon: Fingerprint, detail: 'No recorded events' },
    { label: 'Pending Reviews', value: summary.pending_reviews, icon: ShieldAlert, detail: 'Requires operator attention' },
  ];
  return <div className="shell">
    <aside className={`sidebar ${mobileMenu ? 'open' : ''}`}>
      <div className="brand"><div className="brand-mark"><ScanFace size={26}/></div><div><strong>SMART CAMPUS <span>EYE</span></strong><small>INTELLIGENT ACCESS PLATFORM</small></div><button className="mobile-close" aria-label="Close menu" onClick={() => setMobileMenu(false)}><X size={20}/></button></div>
      <div className="workspace"><div className="workspace-icon"><Shield size={20}/></div><div><strong>Campus Security</strong><small>Administration workspace</small></div><ChevronDown size={16}/></div>
      <p className="nav-caption">WORKSPACE</p><nav>{MENU.map(({label, icon: Icon}) => <button key={label} onClick={() => { setActive(label); setMobileMenu(false); }} className={active === label ? 'nav-link active' : 'nav-link'}><Icon size={18}/><span>{label}</span>{active===label&&<div className="active-indicator"/>}</button>)}</nav>
      <div className="sidebar-bottom"><div className="safety-note"><Shield size={20}/><div><strong>Privacy by design</strong><p>Biometric enrollment requires informed consent and human oversight.</p></div></div><div className="side-help"><CircleHelp size={17}/> Documentation <ArrowUpRight size={15}/></div></div>
    </aside>
    {mobileMenu && <button className="backdrop" aria-label="Close navigation" onClick={() => setMobileMenu(false)}/>}
    <main className="main">
      <header className="topbar"><div className="topbar-left"><button className="menu-btn" aria-label="Open menu" onClick={() => setMobileMenu(true)}><Menu size={21}/></button><span className="breadcrumb">Workspace</span><span className="crumb-slash">/</span><span className="crumb-current">{active}</span></div><div className="topbar-actions"><span className={`api-chip ${apiStatus}`}><span className="status-dot"/>{apiStatus==='connected'?'API Connected':apiStatus==='connecting'?'Connecting...':'API Offline'}</span><button aria-label="Notifications" className="icon-button" onClick={() => setActive('Security Alerts')}><Bell size={19}/></button><div className="avatar" aria-label="Administrator account">SC</div></div></header>
      <div className="content">
        <div className="welcome"><div><span className="eyebrow"><span className="eyebrow-pip"/> SECURITY OPERATIONS CENTER</span><h1>{active === 'Overview' ? 'Campus Overview' : active}</h1><p>{active === 'Overview' ? 'Monitor your campus access infrastructure and security operations in one place.' : FEATURE_INFO[active]}</p></div><div className="welcome-side"><div className="date-pill"><Clock3 size={16}/> System overview</div><span className="version">SCE PLATFORM · V0.1</span></div></div>
        {active === 'Overview' ? <>
          <div className="stats-grid">{cards.map(({label,value,icon:Icon,detail}) => <div className="metric-card" key={label}><div className="metric-head"><span>{label}</span><span className="metric-icon"><Icon size={20}/></span></div><div className="metric-value">{value.toLocaleString()}</div><div className="metric-bottom"><span className="metric-dash">—</span> {detail}</div></div>)}</div>
          <div className="dashboard-grid">
            <section className="panel monitoring"><div className="panel-head"><div><h2><Activity size={18}/> Live Monitoring</h2><p>Camera status and verification activity</p></div><button className="text-button" onClick={() => setActive('Live Monitoring')}>View monitoring <ArrowUpRight size={16}/></button></div><div className="camera-empty"><div className="camera-grid"/><div className="camera-center"><div className="camera-icon"><Camera size={29}/></div><strong>No cameras connected</strong><span>Connect an authorized IP camera or webcam to start monitoring.</span><button onClick={() => setActive('Live Monitoring')}>Explore monitoring <ArrowUpRight size={15}/></button></div><div className="camera-label"><span className="tiny-circle"/> LIVE FEED UNAVAILABLE</div></div><div className="monitor-foot"><span><span className="offline-dot"/> 0 of 0 cameras online</span><span><Eye size={15}/> No active streams</span></div></section>
            <section className="panel system-panel"><div className="panel-head"><div><h2><Shield size={18}/> System Status</h2><p>Current platform readiness</p></div><div className="outline-icon"><Settings2 size={18}/></div></div><div className="system-items"><div className="system-item"><span className="system-symbol"><Activity size={18}/></span><div><strong>Backend API</strong><small>Application service</small></div><span className={`state-text ${apiStatus==='connected'?'healthy':'pending'}`}>{apiStatus==='connected'?'Operational':apiStatus==='connecting'?'Checking':'Offline'}</span></div><div className="system-item"><span className="system-symbol"><ScanFace size={18}/></span><div><strong>Recognition Engine</strong><small>Face recognition pipeline</small></div><span className="state-text pending">Not configured</span></div><div className="system-item"><span className="system-symbol"><Camera size={18}/></span><div><strong>Camera Network</strong><small>Video capture devices</small></div><span className="state-text pending">Not configured</span></div><div className="system-item"><span className="system-symbol"><LockKeyhole size={18}/></span><div><strong>Access Policies</strong><small>Entry decision rules</small></div><span className="state-text pending">Not configured</span></div></div><div className="setup-banner"><CheckCircle2 size={18}/><p><strong>Foundation ready</strong><br/>Configure secure services before enabling biometric access.</p></div></section>
          </div>
          <section className="panel events"><div className="panel-head"><div><h2><Clock3 size={18}/> Recent Activity</h2><p>Auditable campus entry and security events</p></div><div className="event-actions"><label className="search-box"><Search size={15}/><input aria-label="Filter events" placeholder="Search activity" value={filter} onChange={(e)=>setFilter(e.target.value)}/></label></div></div><div className="table-scroll"><table><thead><tr><th>EVENT</th><th>STUDENT</th><th>LOCATION</th><th>STATUS</th><th>TIME</th></tr></thead><tbody><tr><td colSpan={5}><div className="empty-row"><div className="empty-row-icon"><Clock3 size={22}/></div><strong>No activity recorded</strong><span>{filter ? 'No events match your search.' : 'Verified access events will appear here after the system is configured.'}</span></div></td></tr></tbody></table></div></section>
        </> : <section className="panel feature"><div className="feature-icon">{(() => {const Icon = MENU.find(item=>item.label===active)?.icon || LayoutDashboard; return <Icon size={31}/>;})()}</div><h2>{active}</h2><p>{FEATURE_INFO[active]}</p><div className="feature-notice"><Shield size={16}/> This feature is being implemented. No sample or fabricated security data is displayed.</div></section>}
        <footer><span>© Smart Campus Eye · Security through responsible AI</span><span><Shield size={14}/> Privacy-first architecture</span></footer>
      </div>
    </main>
  </div>;
}
export default App;
