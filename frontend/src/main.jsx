import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";
import "./styles.css";
import "./premium.css";

class RecoveryBoundary extends React.Component {
  state={failed:false};
  static getDerivedStateFromError(){return {failed:true};}
  render(){return this.state.failed?<main className="personal-entry"><h1>Let’s reopen your journey.</h1><p>The page could not display your saved state. Your account records have not been cleared.</p><button className="button button--primary" onClick={()=>location.reload()}>Reload safely</button><a href="/?journey=welcome">Return to welcome</a></main>:this.props.children;}
}

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <RecoveryBoundary><App /></RecoveryBoundary>
  </React.StrictMode>,
);
