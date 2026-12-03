import { useCallback, useEffect, useRef, useState } from "react";
import { fetchBlog, fetchSearch, fetchSearches, regenerateBlog } from "./api";
import { AuthProvider, GoogleSignInButton, useAuth } from "./auth";
import type { BlogResponse, SearchSummary } from "./types";
import Composer from "./components/Composer";
import Header from "./components/Header";
import History from "./components/History";
import Outline from "./components/Outline";
import ProgressPill from "./components/ProgressPill";
import ResearchBrief from "./components/ResearchBrief";
import Verdict from "./components/Verdict";

const API_URL = import.meta.env.VITE_API_URL ?? "";

const STAGES = ["Searching the web", "Writing research brief", "Drafting outline", "Editor review"];
const STAGE_KEYS = ["research", "summarize", "outline", "verify_outline"];

function toMarkdown(data: BlogResponse): string {
  const parts = [`# ${data.query}`, ""];
  if (data.research_brief) parts.push("## Research brief", "", data.research_brief, "");
  if (data.sections?.length) {
    parts.push("## Outline", "");
    data.sections.forEach((s, i) => {
      parts.push(`### ${i + 1}. ${s.title}`);
      (s.bullets || []).forEach((b) => parts.push(`- ${b}`));
      parts.push("");
    });
  }
  return parts.join("\n").trim() + "\n";
}

function SignInScreen() {
  return (
    <div className="grid min-h-screen lg:grid-cols-[1.05fr_1fr]">
      <div className="relative hidden flex-col justify-between overflow-hidden bg-pinedeep p-10 text-white lg:flex xl:p-14">
        <div className="flex items-center gap-2.5">
          <span className="inline-flex h-9 w-9 items-center justify-center rounded-[10px] bg-white font-serif text-xl font-bold text-pinedeep">B</span>
          <span className="font-serif text-[22px] font-bold tracking-tight">Blogger</span>
        </div>
        <div className="max-w-md">
          <h1 className="font-serif text-[42px] font-bold leading-[1.08] tracking-tight">From a topic to a post worth publishing.</h1>
          <p className="mt-4 text-[16px] leading-relaxed text-white/75">Blogger researches the live web, shapes an outline, and puts an editor's eye over it — before a single draft line is written.</p>
          <ol className="mt-8 space-y-3">
            {STAGES.map((s, i) => (
              <li key={s} className="flex items-center gap-3 text-[15px]">
                <span className="inline-flex h-7 w-7 items-center justify-center rounded-full bg-white/10 font-mono text-[12px] font-semibold ring-1 ring-white/20">{i + 1}</span>
                {s}
              </li>
            ))}
          </ol>
        </div>
        <p className="font-mono text-[12px] text-white/50">Research-backed · Editor-reviewed · Saved to your library</p>
        <span aria-hidden="true" className="pointer-events-none absolute -right-20 -top-20 h-64 w-64 rounded-full border-[28px] border-white/[0.05]" />
      </div>

      <div className="flex items-center justify-center bg-paper px-5 py-10 dark:bg-night">
        <div className="w-full max-w-sm animate-rise">
          <div className="mb-6 flex items-center gap-2.5 lg:hidden">
            <span className="inline-flex h-9 w-9 items-center justify-center rounded-[10px] bg-pinedeep font-serif text-xl font-bold text-white dark:bg-sage dark:text-[#16241b]">B</span>
            <span className="font-serif text-[22px] font-bold tracking-tight">Blogger</span>
          </div>
          <h2 className="font-serif text-[30px] font-bold leading-tight tracking-tight">Welcome back</h2>
          <p className="mt-2 text-[15px] leading-relaxed text-fog">Sign in to write, research, and reopen everything in your library. Your posts stay private to you.</p>
          <div className="mt-7 rounded-2xl border border-line bg-white p-6 shadow-card dark:border-white/10 dark:bg-panel">
            <GoogleSignInButton />
            <p className="mt-4 text-center text-[13px] leading-relaxed text-fog">Continue with your Google account.<br />No password to remember.</p>
          </div>
          <p className="mt-5 text-center font-mono text-[11px] text-fog">Takes about 10 seconds · Free to start</p>
        </div>
      </div>
    </div>
  );
}

function HowItWorks() {
  const steps = [
    { n: "01", title: "Research", body: "Live web searches across several angles of your topic." },
    { n: "02", title: "Brief", body: "Findings distilled into a sourced research brief." },
    { n: "03", title: "Outline", body: "A structured, section-by-section plan for the post." },
    { n: "04", title: "Review", body: "An editor model critiques and revises before drafting." },
  ];
  return (
    <section aria-label="How Blogger works" className="mt-6 rounded-2xl border border-line bg-white p-5 shadow-card sm:p-6 dark:border-white/10 dark:bg-panel">
      <h2 className="font-serif text-lg font-bold tracking-tight">How it works</h2>
      <div className="mt-4 grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
        {steps.map((s) => (
          <div key={s.n}>
            <p className="font-mono text-[12px] font-semibold text-ochre dark:text-ochrebright">{s.n}</p>
            <h3 className="mt-1.5 text-[15px] font-semibold">{s.title}</h3>
            <p className="mt-1 text-sm leading-relaxed text-fog">{s.body}</p>
          </div>
        ))}
      </div>
    </section>
  );
}

function Workspace() {
  const { token, signOut } = useAuth();
  const [query, setQuery] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<BlogResponse | null>(null);
  const [activeStage, setActiveStage] = useState(0);
  const [history, setHistory] = useState<SearchSummary[]>([]);
  const [historyLoading, setHistoryLoading] = useState(true);
  const [historyUnavailable, setHistoryUnavailable] = useState(false);
  const [selectingId, setSelectingId] = useState<number | null>(null);
  const [selectedId, setSelectedId] = useState<number | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [viewingSaved, setViewingSaved] = useState(false);
  const [libraryCollapsed, setLibraryCollapsed] = useState(false);
  const [copied, setCopied] = useState(false);
  const [regenerating, setRegenerating] = useState(false);
  const [resultView, setResultView] = useState<"outline" | "research" | "editor">("outline");
  const [menuOpen, setMenuOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);
  const resultsRef = useRef<HTMLElement>(null);

  const loadHistory = useCallback(async () => {
    if (!token) return;
    setHistoryLoading(true);
    try {
      setHistory(await fetchSearches(API_URL, token));
      setHistoryUnavailable(false);
    } catch {
      setHistory([]);
      setHistoryUnavailable(true);
    } finally {
      setHistoryLoading(false);
    }
  }, [token]);

  useEffect(() => { void loadHistory(); }, [loadHistory]);

  useEffect(() => {
    if (!sidebarOpen) return;
    function onKey(e: KeyboardEvent) { if (e.key === "Escape") setSidebarOpen(false); }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [sidebarOpen]);

  useEffect(() => { if (result) resultsRef.current?.scrollIntoView({ block: "start" }); }, [result]);
  useEffect(() => { if (!copied) return; const t = setTimeout(() => setCopied(false), 2000); return () => clearTimeout(t); }, [copied]);
  useEffect(() => {
    if (!menuOpen) return;
    function onPointer(e: MouseEvent) { if (menuRef.current && !menuRef.current.contains(e.target as Node)) setMenuOpen(false); }
    function onKey(e: KeyboardEvent) { if (e.key === "Escape") setMenuOpen(false); }
    document.addEventListener("mousedown", onPointer);
    document.addEventListener("keydown", onKey);
    return () => { document.removeEventListener("mousedown", onPointer); document.removeEventListener("keydown", onKey); };
  }, [menuOpen]);

  function newSearch() {
    setQuery(""); setResult(null); setSelectedId(null); setError(""); setSidebarOpen(false); setViewingSaved(false); setLibraryCollapsed(false); setResultView("outline");
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function generate() {
    const topic = query.trim();
    if (!topic) { setError("Enter a topic first — anything you want to write about."); return; }
    if (!token) { setError("Please sign in again."); return; }
    setError(""); setResult(null); setSelectedId(null); setActiveStage(0); setBusy(true); setViewingSaved(false); setLibraryCollapsed(false); setResultView("outline");
    try {
      const data = await fetchBlog(topic, API_URL, token, (stage) => {
        const idx = STAGE_KEYS.indexOf(stage);
        if (idx >= 0) setActiveStage(idx);
      });
      setResult(data); setSelectedId(data.id ?? null); void loadHistory();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
    } finally { setBusy(false); }
  }

  async function openEntry(id: number) {
    if (!token) return;
    setError(""); setSelectingId(id);
    try {
      const data = await fetchSearch(API_URL, id, token);
      setResult(data); setSelectedId(data.id ?? id); setQuery(data.query); setSidebarOpen(false); setViewingSaved(true); setLibraryCollapsed(true); setResultView("outline");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong. Please try again.");
    } finally { setSelectingId(null); }
  }

  async function regenerate() {
    const entryId = result?.id ?? selectedId;
    if (entryId == null) { setError("Save this post before regenerating."); return; }
    if (!token) { setError("Please sign in again."); return; }
    setError(""); setActiveStage(0); setRegenerating(true); setMenuOpen(false);
    try {
      const data = await regenerateBlog(entryId, API_URL, token, (stage) => {
        const idx = STAGE_KEYS.indexOf(stage);
        if (idx >= 0) setActiveStage(idx);
      });
      setResult(data); setSelectedId(data.id ?? entryId); setViewingSaved(true);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Regeneration failed. Please try again.");
    } finally { setRegenerating(false); }
  }

  async function copyResult() {
    if (!result) return;
    try { await navigator.clipboard.writeText(toMarkdown(result)); setCopied(true); } catch { setError("Couldn't copy — your browser blocked clipboard access."); }
  }
  function downloadResult() {
    if (!result) return;
    const slug = result.query.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 60) || "blog-post";
    const url = URL.createObjectURL(new Blob([toMarkdown(result)], { type: "text/markdown" }));
    const a = document.createElement("a"); a.href = url; a.download = `${slug}.md`; a.click();
    URL.revokeObjectURL(url);
  }

  function showLibrary() {
    setLibraryCollapsed(false);
    setSidebarOpen(true);
  }

  const sidebarBody = (
    <History entries={history} loading={historyLoading} unavailable={historyUnavailable} disabled={busy || regenerating} selectingId={selectingId} selectedId={selectedId} onSelect={openEntry} onRetry={loadHistory} />
  );

  return (
    <Shell onMenu={() => setSidebarOpen(true)} onSignOut={signOut} newSearch={newSearch} sidebarBody={sidebarBody} sidebarOpen={sidebarOpen} setSidebarOpen={setSidebarOpen} count={history.length} sidebarCollapsed={viewingSaved && libraryCollapsed} onHideLibrary={viewingSaved ? () => { setLibraryCollapsed(true); setSidebarOpen(false); } : undefined}>
      {!viewingSaved && <Composer query={query} busy={busy || regenerating} error={error} compact={!!result} onQueryChange={setQuery} onSubmit={generate} />}
      {viewingSaved && error && (
        <p role="alert" className="flex items-start gap-2 rounded-xl border border-clay/25 bg-[#fbf0ec] px-4 py-3 text-sm text-clay dark:border-rose/25 dark:bg-rose/[0.08] dark:text-rose">
          <span aria-hidden="true" className="mt-0.5 font-bold">!</span><span>{error}</span>
        </p>
      )}

      {viewingSaved && libraryCollapsed && (
        <div className="flex items-center justify-between gap-3">
          <button type="button" onClick={showLibrary} aria-label="Show library"
            className="inline-flex items-center gap-2 rounded-lg border border-line bg-white px-3 py-1.5 text-[13px] font-semibold shadow-card transition hover:bg-wash dark:border-white/10 dark:bg-panel dark:hover:bg-white/[0.07]">
            <svg width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true"><line x1="3" y1="5" x2="17" y2="5" /><line x1="3" y1="10" x2="17" y2="10" /><line x1="3" y1="15" x2="17" y2="15" /></svg>
            Library
          </button>
          <span className="font-mono text-[11px] text-fog">Reading view</span>
        </div>
      )}

      {(busy || regenerating) && <ProgressPill stages={STAGES} active={activeStage} />}
      {!busy && !result && <HowItWorks />}

      {result && (
        <section ref={resultsRef} className="mt-8 animate-rise scroll-mt-20">
          <div className="flex items-center justify-between gap-3">
            <p className="font-mono text-[11px] font-medium uppercase tracking-[0.14em] text-ochre dark:text-ochrebright">Your post</p>
            <div className="flex items-center gap-2">
            <button type="button" onClick={() => { void regenerate(); }} disabled={regenerating || busy || result.id == null}
              className="inline-flex items-center gap-2 rounded-lg bg-pine px-3.5 py-2 text-sm font-semibold text-white shadow-card transition hover:bg-pinedeep disabled:cursor-not-allowed disabled:opacity-60 dark:bg-sage dark:text-[#16241b] dark:hover:bg-[#b9e4cb]">
              <svg width="15" height="15" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className={regenerating ? "animate-spin" : undefined}><path d="M17 10a7 7 0 1 1-2.05-4.95" /><path d="M17 3v4h-4" /></svg>
              {regenerating ? "Regenerating…" : "Regenerate"}
            </button>
            <div ref={menuRef} className="relative">
              <button type="button" aria-haspopup="menu" aria-expanded={menuOpen} aria-label="Post actions" onClick={() => setMenuOpen((v) => !v)}
                className="inline-flex h-9 w-9 items-center justify-center rounded-lg border border-line bg-white text-ink shadow-card transition hover:bg-wash dark:border-white/10 dark:bg-panel dark:text-white dark:hover:bg-white/[0.07]">
                <svg width="16" height="16" viewBox="0 0 16 16" fill="currentColor" aria-hidden="true"><circle cx="8" cy="3" r="1.6" /><circle cx="8" cy="8" r="1.6" /><circle cx="8" cy="13" r="1.6" /></svg>
              </button>
              {menuOpen && (
                <div role="menu" aria-label="Post actions" className="absolute right-0 z-20 mt-2 w-44 overflow-hidden rounded-xl border border-line bg-white py-1 shadow-lift dark:border-white/10 dark:bg-panel">
                  <button type="button" role="menuitem" onClick={() => { void copyResult(); setMenuOpen(false); }} className="block w-full px-4 py-2 text-left text-sm font-medium transition hover:bg-wash dark:hover:bg-white/[0.07]">{copied ? "Copied ✓" : "Copy markdown"}</button>
                  <button type="button" role="menuitem" onClick={() => { void regenerate(); setMenuOpen(false); }} disabled={regenerating || busy} className="block w-full px-4 py-2 text-left text-sm font-semibold text-pine transition hover:bg-wash disabled:cursor-not-allowed disabled:opacity-60 dark:text-sage dark:hover:bg-white/[0.07]">{regenerating ? "Regenerating…" : "Regenerate"}</button>
                  <button type="button" role="menuitem" onClick={() => { downloadResult(); setMenuOpen(false); }} className="block w-full px-4 py-2 text-left text-sm font-medium transition hover:bg-wash dark:hover:bg-white/[0.07]">Download .md</button>
                </div>
              )}
            </div>
            </div>
          </div>
          <h2 className="mt-2 truncate font-serif text-[28px] font-bold leading-tight tracking-tight" title={result.query}>{result.query}</h2>
          <div className="mt-4 flex flex-wrap gap-2" role="tablist" aria-label="Result views">
            {([
              { key: "outline", label: "Outline" },
              { key: "research", label: "Research brief" },
              { key: "editor", label: "Editor review" },
            ] as const).map((v) => (
              <button
                key={v.key}
                type="button"
                role="tab"
                aria-selected={resultView === v.key}
                onClick={() => setResultView(v.key)}
                className={`rounded-lg border px-3.5 py-2 text-sm font-semibold shadow-card transition ${resultView === v.key ? "border-pine bg-pine text-white dark:border-sage dark:bg-sage dark:text-[#16241b]" : "border-line bg-white hover:bg-wash dark:border-white/10 dark:bg-panel dark:hover:bg-white/[0.07]"}`}
              >
                {v.label}
              </button>
            ))}
          </div>
          <div className="mt-4" role="tabpanel">
            {resultView === "editor" ? (
              <Verdict data={result} />
            ) : resultView === "research" ? (
              <ResearchBrief brief={result.research_brief} />
            ) : (
              <Outline sections={result.sections || []} />
            )}
          </div>
        </section>
      )}
    </Shell>
  );
}

function Shell({ children, onMenu, onSignOut, newSearch, sidebarBody, sidebarOpen, setSidebarOpen, count, sidebarCollapsed = false, onHideLibrary }: {
  children: React.ReactNode; onMenu: () => void; onSignOut: () => void; newSearch: () => void;
  sidebarBody: React.ReactNode; sidebarOpen: boolean; setSidebarOpen: (v: boolean) => void; count: number;
  sidebarCollapsed?: boolean; onHideLibrary?: () => void;
}) {
  const { user } = useAuth();
  const sidebarHead = (
    <div className="flex items-center justify-between gap-2 border-b border-line px-4 py-3.5 dark:border-white/[0.07]">
      <h2 className="font-serif text-[17px] font-bold tracking-tight">Library{count > 0 && <span className="ml-2 rounded-full bg-wash px-2 py-0.5 align-middle font-mono text-[11px] font-medium text-fog dark:bg-white/[0.07]">{count}</span>}</h2>
      <div className="flex items-center gap-1.5">
        {onHideLibrary && (
          <button type="button" onClick={onHideLibrary} aria-label="Hide library while reading" title="Hide library"
            className="inline-flex h-8 w-8 items-center justify-center rounded-lg text-fog transition hover:bg-wash hover:text-ink dark:hover:bg-white/[0.07] dark:hover:text-white">
            <svg width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M12 4l-5 6 5 6" /></svg>
          </button>
        )}
        <button type="button" onClick={newSearch} className="rounded-lg bg-pine px-3 py-1.5 text-[13px] font-semibold text-white transition hover:bg-pinedeep dark:bg-sage dark:text-[#16241b] dark:hover:bg-[#b9e4cb]">+ New post</button>
      </div>
    </div>
  );
  return (
    <div className="min-h-screen bg-paper font-sans text-ink antialiased dark:bg-night">
      <Header onMenu={onMenu} user={user} onSignOut={onSignOut} />
      <div className={sidebarCollapsed ? "mx-auto max-w-3xl px-5 pb-20 pt-6" : "mx-auto flex max-w-6xl items-start gap-6 px-5 pb-20 pt-6"}>
        {!sidebarCollapsed && (
          <aside aria-label="Previous searches sidebar" className="sticky top-24 hidden max-h-[calc(100vh-7rem)] w-80 shrink-0 overflow-y-auto rounded-2xl border border-line bg-white shadow-card lg:block dark:border-white/10 dark:bg-panel">
            {sidebarHead}
            {sidebarBody}
          </aside>
        )}
        <main className="min-w-0 flex-1">{children}</main>
      </div>
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div className="absolute inset-0 bg-black/50 backdrop-blur-[2px] dark:bg-black/50" onClick={() => setSidebarOpen(false)} aria-hidden="true" />
          <aside role="dialog" aria-modal="true" aria-label="Previous searches" className="absolute inset-y-0 left-0 flex w-80 max-w-[85vw] flex-col bg-white shadow-lift dark:border-r dark:border-white/10 dark:bg-panel">
            <div className="flex items-center gap-2">
              <div className="flex-1">{sidebarHead}</div>
              <button type="button" onClick={() => setSidebarOpen(false)} aria-label="Close previous searches" className="mr-3 inline-flex h-8 w-8 shrink-0 items-center justify-center rounded-lg text-fog transition hover:bg-wash dark:hover:bg-white/[0.07]">✕</button>
            </div>
            <div className="flex-1 overflow-y-auto">{sidebarBody}</div>
          </aside>
        </div>
      )}
    </div>
  );
}

function GatedApp() {
  const { user, ready } = useAuth();
  if (!ready) {
    return (
      <div className="flex min-h-screen flex-col items-center justify-center gap-3 bg-paper dark:bg-night">
        <span className="inline-flex h-11 w-11 items-center justify-center rounded-[12px] bg-pinedeep font-serif text-2xl font-bold text-white dark:bg-sage dark:text-[#16241b]">B</span>
        <p className="text-sm text-fog">Opening Blogger…</p>
      </div>
    );
  }
  if (!user) return <SignInScreen />;
  return <Workspace />;
}

export default function App() {
  return (
    <AuthProvider apiUrl={API_URL}>
      <GatedApp />
    </AuthProvider>
  );
}
