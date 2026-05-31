import React from 'react';
import { BrowserRouter as Router, NavLink, Routes, Route } from 'react-router-dom';
import 'bootstrap/dist/css/bootstrap.min.css';
import Dashboard from './pages/Dashboard';
import Settings from './pages/Settings';
import SocialCallback from './pages/SocialCallback';
import './App.css';

function App() {
  return (
    <Router>
      <div className="App">
        <nav className="app-navbar navbar navbar-expand-lg">
          <div className="container app-shell">
            <NavLink className="navbar-brand app-brand" to="/">
              <span className="app-brand-mark">SP</span>
              <span>
                <strong>Social Poster</strong>
                <small>Repurpose YouTube into channel-ready social content</small>
              </span>
            </NavLink>
            <div className="navbar-nav app-nav-links">
              <NavLink className="nav-link" to="/" end>
                Dashboard
              </NavLink>
              <NavLink className="nav-link" to="/settings">
                Settings
              </NavLink>
            </div>
          </div>
        </nav>

        <main className="container app-shell app-main">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/settings" element={<Settings />} />
            <Route path="/social/callback" element={<SocialCallback />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
