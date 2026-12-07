import { useEffect, useState } from "react";
import { Play, Power, ShieldCheck } from "lucide-react";
import { LanguageCode, SourceItem } from "@/types/property";

interface AdminStats {
  total_properties: number;
  active_properties: number;
  total_listings: number;
  total_users: number;
  pending_duplicates: number;
  recent_errors: number;
}

interface AdminPageProps {
  lang: LanguageCode;
}

export function AdminPage({ lang }: AdminPageProps) {
  const [stats, setStats] = useState<AdminStats | null>(null);
  const [sources, setSources] = useState<SourceItem[]>([]);
  const [statusMessage, setStatusMessage] = useState<string>("");

  const loadData = () => {
    fetch("/api/v1/admin/stats")
      .then((r) => (r.ok ? r.json() : null))
      .then(setStats)
      .catch(() => setStats(null));

    fetch("/api/v1/admin/sources")
      .then((r) => (r.ok ? r.json() : []))
      .then(setSources)
      .catch(() => setSources([]));
  };

  useEffect(() => {
    loadData();
  }, []);

  const toggleSource = async (src: SourceItem) => {
    const res = await fetch(`/api/v1/admin/sources/${src.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ is_enabled: !src.is_enabled }),
    });
    if (res.ok) loadData();
  };

  const triggerRun = async () => {
    const res = await fetch("/api/v1/admin/sources/run", { method: "POST" });
    if (res.ok) {
      setStatusMessage(
        lang === "ru" ? "Обновление источников поставлено в очередь." : "Osvežavanje izvora je pokrenuto."
      );
    }
  };

  return (
    <div className="space-y-5 pb-24">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <ShieldCheck className="h-5 w-5 text-brand-green" />
          <h2 className="text-base font-bold text-brand-navy">
            {lang === "ru" ? "Панель администратора" : "Admin panel"}
          </h2>
        </div>

        <button
          type="button"
          onClick={triggerRun}
          className="inline-flex items-center gap-1.5 rounded-xl bg-brand-green px-3 py-2 text-xs font-semibold text-white"
        >
          <Play className="h-3.5 w-3.5" />
          {lang === "ru" ? "Запустить парсеры" : "Pokreni parsere"}
        </button>
      </div>

      {statusMessage && (
        <p className="rounded-xl bg-brand-green/10 px-3 py-2 text-xs font-medium text-brand-green">
          {statusMessage}
        </p>
      )}

      {stats && (
        <div className="grid grid-cols-2 gap-3">
          <div className="rounded-2xl bg-brand-surface p-3.5">
            <p className="text-xs text-slate-500">{lang === "ru" ? "Активные объекты" : "Aktivni oglasi"}</p>
            <p className="mt-1 text-xl font-bold text-brand-navy">{stats.active_properties}</p>
          </div>
          <div className="rounded-2xl bg-brand-surface p-3.5">
            <p className="text-xs text-slate-500">{lang === "ru" ? "Дубликаты (проверка)" : "Duplikati na proveri"}</p>
            <p className="mt-1 text-xl font-bold text-brand-navy">{stats.pending_duplicates}</p>
          </div>
          <div className="rounded-2xl bg-brand-surface p-3.5">
            <p className="text-xs text-slate-500">{lang === "ru" ? "Пользователи" : "Korisnici"}</p>
            <p className="mt-1 text-xl font-bold text-brand-navy">{stats.total_users}</p>
          </div>
          <div className="rounded-2xl bg-brand-surface p-3.5">
            <p className="text-xs text-slate-500">{lang === "ru" ? "Ошибки / жалобы" : "Greške / prijave"}</p>
            <p className="mt-1 text-xl font-bold text-brand-navy">{stats.recent_errors}</p>
          </div>
        </div>
      )}

      <div className="space-y-2">
        <h3 className="text-xs font-bold uppercase tracking-wide text-slate-500">
          {lang === "ru" ? "Источники" : "Izvori"}
        </h3>
        {sources.map((src) => (
          <div
            key={src.id}
            className="flex items-center justify-between rounded-2xl border border-slate-100 bg-white p-3.5 shadow-xs"
          >
            <div>
              <p className="text-sm font-semibold text-brand-navy">{src.name}</p>
              <p className="text-xs text-slate-500">{src.base_url}</p>
            </div>
            <button
              type="button"
              onClick={() => toggleSource(src)}
              className={`inline-flex items-center gap-1 rounded-xl px-3 py-1.5 text-xs font-semibold ${
                src.is_enabled
                  ? "bg-brand-green/10 text-brand-green"
                  : "bg-slate-100 text-slate-500"
              }`}
            >
              <Power className="h-3.5 w-3.5" />
              {src.is_enabled ? "ON" : "OFF"}
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
