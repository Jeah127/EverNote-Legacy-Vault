import { useState } from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { Layout } from "./components/Layout";
import { HomePage } from "./pages/HomePage";
import { SignInPage } from "./pages/SignInPage";
import { PlaceholderSection } from "./pages/PlaceholderSection";

export function App() {
  const [currentRole, setCurrentRole] = useState<"OWNER" | "ASKER" | null>(null);

  return (
    <BrowserRouter>
      <Routes>
        <Route element={<Layout currentRole={currentRole} onSwitchRole={setCurrentRole} />}>
          <Route path="/" element={<HomePage currentRole={currentRole} />} />
          <Route path="/signin" element={<SignInPage onSelectRole={setCurrentRole} />} />

          <Route path="/owner" element={<PlaceholderSection area="Owner Area" title="Vault Owner Dashboard" description="Overview of vault status, recent entries, and quick actions." />} />
          <Route path="/owner/memories" element={<PlaceholderSection area="Owner Area" title="My Memories" description="Create and manage legacy memories, letters, and daily reflections." />} />
          <Route path="/owner/rules" element={<PlaceholderSection area="Owner Area" title="Family & Sharing Rules (DSL)" description="Define EBNF access rules and manage beneficiaries." />} />
          <Route path="/owner/mood" element={<PlaceholderSection area="Owner Area" title="Mood Check-In" description="Track daily mood reflections and positivity trends." />} />
          <Route path="/owner/activity" element={<PlaceholderSection area="Owner Area" title="Recent Vault Activity" description="Immutable audit log of vault events." />} />

          <Route path="/asker" element={<PlaceholderSection area="Asker Area" title="Asker Portal" description="Entry point for permitted family memories and grounded Q&A." />} />
          <Route path="/asker/memories" element={<PlaceholderSection area="Asker Area" title="Shared Memories" description="View memories authorized by the Vault Owner's sharing rules." />} />
          <Route path="/asker/qa" element={<PlaceholderSection area="Asker Area" title="Ask Memory AI" description="Ask grounded questions backed by verified [Memory ID] citations." />} />

          <Route path="*" element={<Navigate to="/signin" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
