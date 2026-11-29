import React, { useEffect, useState } from "react";

interface VaultEntryItem {
  block_index: number;
  entry_id: string;
  entry_type: "DiaryEntry" | "LetterOfWishes" | "AudioMemoryEntry";
  title: string;
  text: string;
  date: string;
  tags: string[];
  recipient?: string | null;
  release_date?: string | null;
  previous_hash: string;
  entry_hash: string;
}

const API_BASE = "http://127.0.0.1:8000";

export const OwnerMemoriesPage: React.FC = () => {
  const [activeView, setActiveView] = useState<"WRITE" | "LIST">("WRITE");
  const [entries, setEntries] = useState<VaultEntryItem[]>([]);
  const [loading, setLoading] = useState<boolean>(false);

  const [title, setTitle] = useState("");
  const [date, setDate] = useState(() => new Date().toISOString().split("T")[0]);
  const [entryType, setEntryType] = useState<"DiaryEntry" | "LetterOfWishes" | "AudioMemoryEntry">("DiaryEntry");
  const [tagsInput, setTagsInput] = useState("");
  const [text, setText] = useState("");
  const [recipient, setRecipient] = useState("");
  const [releaseDate, setReleaseDate] = useState("");

  const [banner, setBanner] = useState<{ type: "error" | "success"; message: string } | null>(null);

  const fetchEntries = async () => {
    setLoading(true);
    try {
      const response = await fetch(`${API_BASE}/api/entries`);
      const data = await response.json();
      if (!response.ok) {
        setBanner({ type: "error", message: data.message || "Unable to load entries from the vault." });
        return;
      }
      const sorted = [...(data.entries || [])].sort(
        (a: VaultEntryItem, b: VaultEntryItem) => a.date.localeCompare(b.date) || a.block_index - b.block_index
      );
      setEntries(sorted);
    } catch {
      setBanner({
        type: "error",
        message: "Unable to connect to the vault server. Please start the Python backend on port 8000.",
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEntries();
  }, []);

  const handleSaveEntry = async (e: React.FormEvent) => {
    e.preventDefault();
    setBanner(null);

    try {
      const response = await fetch(`${API_BASE}/api/entries`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title,
          date,
          entry_type: entryType,
          tags: tagsInput,
          text,
          recipient,
          release_date: releaseDate,
        }),
      });
      const data = await response.json();

      if (!response.ok) {
        setBanner({ type: "error", message: data.message || "Failed to append entry to vault." });
        return;
      }

      setTitle("");
      setDate(new Date().toISOString().split("T")[0]);
      setTagsInput("");
      setText("");
      setRecipient("");
      setReleaseDate("");
      await fetchEntries();
      setActiveView("LIST");
      setBanner({
        type: "success",
        message: data.message || "Entry permanently appended and sealed with SHA-256.",
      });
    } catch {
      setBanner({
        type: "error",
        message: "Unable to connect to the vault server. Please start the Python backend on port 8000.",
      });
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 border-b border-slate-200 pb-4">
        <div>
          <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Owner Area • Append-Only Store
          </span>
          <h1 className="text-2xl font-bold text-slate-900 mt-1">My Memories &amp; Legacy Entries</h1>
        </div>

        <div className="inline-flex rounded-lg border border-slate-200 bg-white p-1 shadow-sm">
          <button
            type="button"
            onClick={() => {
              setBanner(null);
              setActiveView("WRITE");
            }}
            className={`px-4 py-2 rounded-md text-sm font-semibold transition-colors ${
              activeView === "WRITE"
                ? "bg-slate-900 text-white"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
            }`}
          >
            Write New Entry (WF-04)
          </button>
          <button
            type="button"
            onClick={() => {
              setBanner(null);
              setActiveView("LIST");
              fetchEntries();
            }}
            className={`px-4 py-2 rounded-md text-sm font-semibold transition-colors ${
              activeView === "LIST"
                ? "bg-slate-900 text-white"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
            }`}
          >
            Total Entries ({entries.length})
          </button>
        </div>
      </div>

      {banner && (
        <div
          role="alert"
          className={`rounded-lg border px-4 py-3 text-sm font-medium ${
            banner.type === "error"
              ? "bg-red-50 border-red-300 text-red-800"
              : "bg-emerald-50 border-emerald-300 text-emerald-800"
          }`}
        >
          {banner.message}
        </div>
      )}

      {activeView === "WRITE" && (
        <section className="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <div className="mb-6">
            <h2 className="text-lg font-bold text-slate-900">Write New Entry</h2>
            <p className="text-sm text-slate-600 mt-1">
              Once saved, entries are cryptographically chained with SHA-256 and cannot be edited or deleted.
            </p>
          </div>

          <form onSubmit={handleSaveEntry} className="space-y-5" noValidate>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label htmlFor="entry-title" className="block text-sm font-semibold text-slate-700 mb-1">
                  Entry Title *
                </label>
                <input
                  id="entry-title"
                  type="text"
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  placeholder="e.g., Graduation Day Reflections"
                  className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
                />
              </div>

              <div>
                <label htmlFor="entry-date" className="block text-sm font-semibold text-slate-700 mb-1">
                  Entry Date *
                </label>
                <input
                  id="entry-date"
                  type="date"
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
                />
              </div>

              <div>
                <label htmlFor="entry-type" className="block text-sm font-semibold text-slate-700 mb-1">
                  Entry Mode / Type
                </label>
                <select
                  id="entry-type"
                  value={entryType}
                  onChange={(e) =>
                    setEntryType(e.target.value as "DiaryEntry" | "LetterOfWishes" | "AudioMemoryEntry")
                  }
                  className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-slate-900"
                >
                  <option value="DiaryEntry">Diary Entry</option>
                  <option value="LetterOfWishes">Letter of Wishes</option>
                  <option value="AudioMemoryEntry">Audio Memory Transcript</option>
                </select>
              </div>

              <div>
                <label htmlFor="entry-tags" className="block text-sm font-semibold text-slate-700 mb-1">
                  Tags (comma-separated)
                </label>
                <input
                  id="entry-tags"
                  type="text"
                  value={tagsInput}
                  onChange={(e) => setTagsInput(e.target.value)}
                  placeholder="family, milestone, advice"
                  className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
                />
              </div>
            </div>

            {entryType === "LetterOfWishes" && (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4 rounded-lg bg-amber-50/70 border border-amber-200 p-4">
                <div>
                  <label htmlFor="entry-recipient" className="block text-sm font-semibold text-slate-800 mb-1">
                    Recipient Name / ID *
                  </label>
                  <input
                    id="entry-recipient"
                    type="text"
                    value={recipient}
                    onChange={(e) => setRecipient(e.target.value)}
                    placeholder="e.g., Maria Dela Cruz"
                    className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
                  />
                </div>
                <div>
                  <label htmlFor="entry-release-date" className="block text-sm font-semibold text-slate-800 mb-1">
                    Release Date *
                  </label>
                  <input
                    id="entry-release-date"
                    type="date"
                    value={releaseDate}
                    onChange={(e) => setReleaseDate(e.target.value)}
                    className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
                  />
                </div>
              </div>
            )}

            <div>
              <label htmlFor="entry-text" className="block text-sm font-semibold text-slate-700 mb-1">
                Memory / Letter Content *
              </label>
              <textarea
                id="entry-text"
                rows={6}
                value={text}
                onChange={(e) => setText(e.target.value)}
                placeholder="Write your memory, reflection, or letter of wishes here..."
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-slate-900"
              />
            </div>

            <div className="flex items-center justify-between pt-2">
              <span className="text-xs text-slate-500">
                SHA-256 tamper-evident seal will be generated upon saving.
              </span>
              <button
                type="submit"
                className="bg-slate-900 text-white text-sm font-semibold px-5 py-2.5 rounded-md hover:bg-slate-800 transition-colors"
              >
                Append &amp; Seal Entry
              </button>
            </div>
          </form>
        </section>
      )}

      {activeView === "LIST" && (
        <section className="space-y-4">
          <div className="flex items-center justify-between bg-white rounded-xl border border-slate-200 px-5 py-4 shadow-sm">
            <div>
              <h2 className="text-lg font-bold text-slate-900">Saved Vault Entries (Chronological)</h2>
              <p className="text-xs text-slate-500">
                Ordered by entry date. Edit and delete actions are permanently disabled to guarantee immutability.
              </p>
            </div>
            <span className="text-xs font-semibold px-3 py-1 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
              Append-Only Verified
            </span>
          </div>

          {loading ? (
            <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
              Loading vault entries...
            </div>
          ) : entries.length === 0 ? (
            <div className="bg-white rounded-xl border border-slate-200 p-8 text-center text-sm text-slate-500">
              No entries recorded in the vault yet.
            </div>
          ) : (
            <div className="space-y-3">
              {entries.map((entry) => (
                <article
                  key={entry.entry_id}
                  className="bg-white rounded-xl border border-slate-200 p-5 shadow-sm space-y-3"
                >
                  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-1">
                    <h3 className="text-base font-bold text-slate-900">{entry.title}</h3>
                    <div className="text-xs font-medium text-slate-500">
                      <span>{entry.date}</span>
                      <span className="mx-1.5">•</span>
                      <span className="text-slate-700 font-semibold">{entry.entry_type}</span>
                      {entry.entry_type === "LetterOfWishes" && entry.recipient && (
                        <>
                          <span className="mx-1.5">•</span>
                          <span>
                            To: <strong>{entry.recipient}</strong> (Release: {entry.release_date})
                          </span>
                        </>
                      )}
                    </div>
                  </div>

                  <p className="text-sm text-slate-700 whitespace-pre-wrap">{entry.text}</p>

                  {entry.tags.length > 0 && (
                    <div className="flex flex-wrap gap-1.5">
                      {entry.tags.map((tag) => (
                        <span
                          key={`${entry.entry_id}-${tag}`}
                          className="text-xs font-medium px-2.5 py-0.5 rounded-full bg-slate-100 text-slate-700"
                        >
                          #{tag}
                        </span>
                      ))}
                    </div>
                  )}

                  <div className="pt-2 border-t border-dashed border-slate-200 flex items-center justify-between text-xs font-mono text-slate-500">
                    <span>Block #{entry.block_index}</span>
                    <span>SHA-256: {entry.entry_hash.slice(0, 28)}…</span>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      )}
    </div>
  );
};
