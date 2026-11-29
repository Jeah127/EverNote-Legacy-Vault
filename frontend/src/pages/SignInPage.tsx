import React, { useState } from "react";
import { useNavigate } from "react-router-dom";

interface SignInPageProps {
  onSelectRole: (role: "OWNER" | "ASKER") => void;
}

export const SignInPage: React.FC<SignInPageProps> = ({ onSelectRole }) => {
  const [selectedRole, setSelectedRole] = useState<"OWNER" | "ASKER">("OWNER");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const navigate = useNavigate();

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSelectRole(selectedRole);
    navigate(selectedRole === "OWNER" ? "/owner" : "/asker");
  };

  return (
    <div className="max-w-md mx-auto mt-8 bg-white p-6 rounded-xl border border-slate-200 shadow-sm">
      <h1 className="text-2xl font-bold text-slate-900">Sign In to EverNote</h1>
      <p className="text-sm text-slate-600 mt-1">
        Placeholder authentication screen — select a role to preview navigation.
      </p>

      <div className="grid grid-cols-2 gap-2 mt-5 p-1 bg-slate-100 rounded-lg">
        <button
          type="button"
          onClick={() => setSelectedRole("OWNER")}
          className={`py-2 text-sm font-medium rounded-md transition ${
            selectedRole === "OWNER" ? "bg-white text-slate-900 shadow-sm" : "text-slate-600 hover:text-slate-900"
          }`}
        >
          Vault Owner
        </button>
        <button
          type="button"
          onClick={() => setSelectedRole("ASKER")}
          className={`py-2 text-sm font-medium rounded-md transition ${
            selectedRole === "ASKER" ? "bg-white text-slate-900 shadow-sm" : "text-slate-600 hover:text-slate-900"
          }`}
        >
          Asker (Family)
        </button>
      </div>

      <form onSubmit={handleSubmit} className="mt-5 space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700">Username</label>
          <input
            type="text"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder={selectedRole === "OWNER" ? "elena" : "maria"}
            className="mt-1 w-full px-3 py-2 border border-slate-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
          />
        </div>

        {selectedRole === "OWNER" ? (
          <div>
            <label className="block text-sm font-medium text-slate-700">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              className="mt-1 w-full px-3 py-2 border border-slate-300 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
            />
          </div>
        ) : (
          <div className="p-3 bg-slate-50 border border-dashed border-slate-300 rounded-md text-xs text-slate-600 text-center">
            Face ID Camera Capture Placeholder
          </div>
        )}

        <button
          type="submit"
          className="w-full py-2.5 bg-slate-900 text-white text-sm font-semibold rounded-md hover:bg-slate-800"
        >
          Continue as {selectedRole === "OWNER" ? "Vault Owner" : "Asker"}
        </button>
      </form>
    </div>
  );
};
