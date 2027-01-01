export const Stats = ({ items }) => <div className="stats mt-2">{items.map(([label, value]) =>
  <div key={label} className="stat"><b>{value ?? 0}</b>{label}</div>)}</div>
export const Badge = ({ status }) => <span className={'badge ' + status}>{status}</span>
export const Stars = ({ value = 0 }) => <span title={value.toFixed(1) + ' out of 5'} className="text-amber-500">
  {'★'.repeat(Math.round(value))}<span className="text-slate-300">{'★'.repeat(5 - Math.round(value))}</span></span>
export const Empty = ({ children }) => <p className="empty">{children}</p>
