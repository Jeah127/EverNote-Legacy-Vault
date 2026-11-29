import React from "react";
import { Link } from "react-router-dom";

interface HomePageProps {
  currentRole: "OWNER" | "ASKER" | null;
}

export const HomePage: React.FC<HomePageProps> = ({ currentRole }) => {
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-8 text-center max-w-2xl mx-auto mt-6">
      <h1 className="text-2xl font-bold text-slate-900">EverNote Digital Legacy Vault</h1>
      <p className="text-slate-600 mt-2 text-sm">
        Application skeleton initialized. Use the navigation bar above or sign in to access the Owner and Asker areas.
      </p>

      <div className="mt-6 flex flex-wrap justify-center gap-3">
        {!currentRole && (
          <Link to="/signin" className="px-4 py-2 bg-slate-900 text-white text-sm font-medium rounded-md hover:bg-slate-800">
            Go to Sign-In Page
          </Link>
        )}
        {currentRole === "OWNER" && (
          <Link to="/owner" className="px-4 py-2 bg-slate-900 text-white text-sm font-medium rounded-md hover:bg-slate-800">
            Open Owner Area
          </Link>
        )}
        {currentRole === "ASKER" && (
          <Link to="/asker" className="px-4 py-2 bg-slate-900 text-white text-sm font-medium rounded-md hover:bg-slate-800">
            Open Asker Area
          </Link>
        )}
      </div>
    </div>
  );
};
