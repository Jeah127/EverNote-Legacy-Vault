import React from "react";
import { Link, NavLink, Outlet, useNavigate } from "react-router-dom";

interface LayoutProps {
  currentRole: "OWNER" | "ASKER" | null;
  onSwitchRole: (role: "OWNER" | "ASKER" | null) => void;
}

export const Layout: React.FC<LayoutProps> = ({ currentRole, onSwitchRole }) => {
  const navigate = useNavigate();

  const handleSignOut = () => {
    onSwitchRole(null);
    navigate("/signin");
  };

  const navLinkClass = ({ isActive }: { isActive: boolean }) =>
    `px-3 py-1.5 rounded-md text-sm font-medium transition-colors ${
      isActive ? "bg-slate-900 text-white" : "text-slate-600 hover:bg-slate-100 hover:text-slate-900"
    }`;

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 text-slate-900">
      <div className="w-full bg-amber-900 text-amber-50 text-xs sm:text-sm font-semibold px-4 py-2 text-center border-b border-amber-700 select-none">
        NOTICE: NOT A LEGAL WILL — EverNote is a personal digital legacy diary and memory vault, not a legally binding will.
      </div>

      <header className="bg-white border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-6">
            <Link to="/" className="text-lg font-bold tracking-tight text-slate-900">
              EverNote
            </Link>

            <nav aria-label="Primary Navigation" className="hidden md:flex items-center gap-1">
              <NavLink to="/" end className={navLinkClass}>Home</NavLink>

              {currentRole === "OWNER" && (
                <>
                  <NavLink to="/owner" end className={navLinkClass}>Owner Dashboard</NavLink>
                  <NavLink to="/owner/memories" className={navLinkClass}>My Memories</NavLink>
                  <NavLink to="/owner/rules" className={navLinkClass}>Sharing Rules</NavLink>
                  <NavLink to="/owner/mood" className={navLinkClass}>Mood Check-In</NavLink>
                  <NavLink to="/owner/activity" className={navLinkClass}>Vault Activity</NavLink>
                </>
              )}

              {currentRole === "ASKER" && (
                <>
                  <NavLink to="/asker" end className={navLinkClass}>Asker Portal</NavLink>
                  <NavLink to="/asker/memories" className={navLinkClass}>Shared Memories</NavLink>
                  <NavLink to="/asker/qa" className={navLinkClass}>Ask Memory AI</NavLink>
                </>
              )}
            </nav>
          </div>

          <div className="flex items-center gap-3">
            {currentRole ? (
              <>
                <span className="text-xs font-semibold uppercase px-2.5 py-1 rounded-full bg-slate-100 text-slate-700">
                  Role: {currentRole}
                </span>
                <button
                  onClick={handleSignOut}
                  className="text-sm font-medium text-slate-600 hover:text-slate-900 px-3 py-1.5 border border-slate-300 rounded-md"
                >
                  Sign Out
                </button>
              </>
            ) : (
              <Link
                to="/signin"
                className="text-sm font-medium bg-slate-900 text-white px-4 py-1.5 rounded-md hover:bg-slate-800"
              >
                Sign In
              </Link>
            )}
          </div>
        </div>
      </header>

      <main className="flex-1 max-w-6xl w-full mx-auto px-4 py-8">
        <Outlet />
      </main>
    </div>
  );
};
