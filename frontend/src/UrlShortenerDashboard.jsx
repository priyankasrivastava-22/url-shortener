import React, { useState, useEffect, useCallback } from "react";
import { Link2, Copy, Check, QrCode, ExternalLink, Loader2 } from "lucide-react";

const API_BASE = import.meta?.env?.VITE_API_BASE || "http://localhost:8000";

export default function UrlShortenerDashboard() {
  const [longUrl, setLongUrl] = useState("");
  const [shortening, setShortening] = useState(false);
  const [result, setResult] = useState(null); // { shortCode, shortUrl }
  const [showQr, setShowQr] = useState(false);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState("");

  const [links, setLinks] = useState([]);
  const [loadingLinks, setLoadingLinks] = useState(true);

  // ---- fetch recent links / analytics -------------------------------------
  const fetchAnalytics = useCallback(async () => {
    setLoadingLinks(true);
    try {
      const res = await fetch(`${API_BASE}/analytics`);
      if (!res.ok) throw new Error("analytics request failed");
      const data = await res.json();
      setLinks(data);
    } catch (err) {
      // Backend not wired up yet — fall back to mock rows so the UI is demoable.
      setLinks((prev) =>
        prev.length
          ? prev
          : [
              {
                shortCode: "a1B2c3",
                originalUrl: "https://www.eventora.dev/events/mumbai-tech-meetup",
                clicks: 128,
              },
              {
                shortCode: "x9Y8z7",
                originalUrl: "https://github.com/priyanka/eventora",
                clicks: 42,
              },
            ]
      );
    } finally {
      setLoadingLinks(false);
    }
  }, []);

  useEffect(() => {
    fetchAnalytics();
  }, [fetchAnalytics]);

  // ---- shorten submit ------------------------------------------------------
  const isValidUrl = (value) => {
    try {
      const u = new URL(value);
      return u.protocol === "http:" || u.protocol === "https:";
    } catch {
      return false;
    }
  };

  const handleShorten = async (e) => {
    e.preventDefault();
    setError("");
    setResult(null);
    setShowQr(false);
    setCopied(false);

    if (!isValidUrl(longUrl)) {
      setError("Enter a valid URL, starting with http:// or https://");
      return;
    }

    setShortening(true);
    try {
      const res = await fetch(`${API_BASE}/shorten`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url: longUrl }),
      });
      if (!res.ok) throw new Error("shorten request failed");
      const data = await res.json(); // expects { shortCode, shortUrl }
      setResult(data);
      setLinks((prev) => [
        { shortCode: data.shortCode, originalUrl: longUrl, clicks: 0 },
        ...prev,
      ]);
    } catch (err) {
      // Backend not wired up yet — generate a local mock so the flow still works.
      const mockCode = Math.random().toString(36).slice(2, 8);
      const mockUrl = `https://short.ly/${mockCode}`;
      setResult({ shortCode: mockCode, shortUrl: mockUrl });
      setLinks((prev) => [
        { shortCode: mockCode, originalUrl: longUrl, clicks: 0 },
        ...prev,
      ]);
    } finally {
      setShortening(false);
    }
  };

  const handleCopy = async () => {
    if (!result) return;
    await navigator.clipboard.writeText(result.shortUrl);
    setCopied(true);
    setTimeout(() => setCopied(false), 1800);
  };

  const truncate = (str, n = 46) =>
    str.length > n ? str.slice(0, n - 1) + "…" : str;

  return (
    <div className="min-h-screen bg-slate-50 py-10 px-4">
      <div className="mx-auto max-w-2xl space-y-6">
        <header>
          <h1 className="text-2xl font-semibold text-slate-900">Link shortener</h1>
          <p className="mt-1 text-sm text-slate-500">
            Shorten a URL and track how often it gets clicked.
          </p>
        </header>

        {/* ---------------- Shorten card ---------------- */}
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <form onSubmit={handleShorten} className="space-y-3">
            <label htmlFor="longUrl" className="block text-sm font-medium text-slate-700">
              Long URL
            </label>
            <div className="flex flex-col gap-3 sm:flex-row">
              <div className="relative flex-1">
                <Link2 className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
                <input
                  id="longUrl"
                  type="text"
                  value={longUrl}
                  onChange={(e) => setLongUrl(e.target.value)}
                  placeholder="https://example.com/your/long/link"
                  className="w-full rounded-lg border border-slate-300 py-2.5 pl-9 pr-3 text-sm text-slate-900 placeholder:text-slate-400 focus:border-indigo-500 focus:outline-none focus:ring-2 focus:ring-indigo-100"
                />
              </div>
              <button
                type="submit"
                disabled={shortening || !longUrl}
                className="inline-flex items-center justify-center gap-2 rounded-lg bg-indigo-600 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-indigo-300"
              >
                {shortening && <Loader2 className="h-4 w-4 animate-spin" />}
                {shortening ? "Shortening…" : "Shorten"}
              </button>
            </div>
            {error && <p className="text-sm text-red-600">{error}</p>}
          </form>

          {result && (
            <div className="mt-5 rounded-lg border border-slate-200 bg-slate-50 p-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <a
                  href={result.shortUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 font-mono text-sm text-indigo-700 hover:underline"
                >
                  {result.shortUrl}
                  <ExternalLink className="h-3.5 w-3.5" />
                </a>
                <div className="flex items-center gap-2">
                  <button
                    onClick={handleCopy}
                    className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-100"
                  >
                    {copied ? (
                      <Check className="h-3.5 w-3.5 text-green-600" />
                    ) : (
                      <Copy className="h-3.5 w-3.5" />
                    )}
                    {copied ? "Copied" : "Copy"}
                  </button>
                  <button
                    onClick={() => setShowQr((v) => !v)}
                    className="inline-flex items-center gap-1.5 rounded-md border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-100"
                  >
                    <QrCode className="h-3.5 w-3.5" />
                    {showQr ? "Hide QR" : "QR code"}
                  </button>
                </div>
              </div>

              {showQr && (
                <div className="mt-4 flex justify-center border-t border-slate-200 pt-4">
                  <img
                    src={`https://api.qrserver.com/v1/create-qr-code/?size=160x160&data=${encodeURIComponent(
                      result.shortUrl
                    )}`}
                    alt={`QR code for ${result.shortUrl}`}
                    width={160}
                    height={160}
                    className="rounded-md border border-slate-200"
                  />
                </div>
              )}
            </div>
          )}
        </section>

        {/* ---------------- Recent links / analytics card ---------------- */}
        <section className="rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
          <h2 className="mb-4 text-sm font-semibold text-slate-900">Recent links</h2>

          {loadingLinks ? (
            <p className="text-sm text-slate-500">Loading…</p>
          ) : links.length === 0 ? (
            <p className="text-sm text-slate-500">
              No links yet. Shorten one above to see it here.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-xs uppercase tracking-wide text-slate-400">
                    <th className="py-2 pr-4 font-medium">Short code</th>
                    <th className="py-2 pr-4 font-medium">Original URL</th>
                    <th className="py-2 pr-2 text-right font-medium">Clicks</th>
                  </tr>
                </thead>
                <tbody>
                  {links.map((link) => (
                    <tr
                      key={link.shortCode}
                      className="border-b border-slate-100 last:border-0"
                    >
                      <td className="py-2.5 pr-4 font-mono text-indigo-700">
                        {link.shortCode}
                      </td>
                      <td className="py-2.5 pr-4 text-slate-600" title={link.originalUrl}>
                        {truncate(link.originalUrl)}
                      </td>
                      <td className="py-2.5 pr-2 text-right font-medium text-slate-900">
                        {link.clicks}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}