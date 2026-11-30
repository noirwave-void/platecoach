import {leaveDemo} from '../api/demoSession.js';
export function DemoActions({className=''}){
  return <div className={`demo-mode-actions ${className}`}><button type="button" onClick={()=>leaveDemo('personal')}>Start my own journey <span aria-hidden="true">↗</span></button><button type="button" onClick={()=>leaveDemo('welcome')}>Exit demo</button></div>;
}
export default function DemoModeBanner(){
  return <aside className="demo-mode-banner" aria-label="Demo mode"><div><span className="status-dot"/><span><strong>Demo mode</strong><small>Sample data · may reset after restart</small></span></div><DemoActions/></aside>;
}
