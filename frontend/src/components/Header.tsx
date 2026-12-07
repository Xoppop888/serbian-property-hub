import { Building2 } from "lucide-react";
import { CurrencyCode, LanguageCode } from "@/types/property";

interface HeaderProps {
  lang: LanguageCode;
  currency: CurrencyCode;
  onToggleLang: (lang: LanguageCode) => void;
  onToggleCurrency: (currency: CurrencyCode) => void;
}

export function Header({ lang, currency, onToggleLang, onToggleCurrency }: HeaderProps) {
  return (
    <header className="sticky top-0 z-30 border-b border-slate-100 bg-white/95 px-4 py-3 backdrop-blur">
      <div className="mx-auto flex max-w-2xl items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-brand-green text-white">
            <Building2 className="h-4 w-4" />
          </div>
          <span className="text-sm font-bold tracking-tight text-brand-navy">
            Serbian Property Hub
          </span>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => onToggleCurrency(currency === "EUR" ? "RSD" : "EUR")}
            className="rounded-lg bg-slate-100 px-2.5 py-1 text-xs font-semibold text-brand-navy transition hover:bg-slate-200"
          >
            {currency}
          </button>

          <div className="flex rounded-lg bg-slate-100 p-0.5 text-xs font-semibold">
            <button
              type="button"
              onClick={() => onToggleLang("sr")}
              className={`rounded-md px-2 py-1 transition ${
                lang === "sr" ? "bg-white text-brand-navy shadow-sm" : "text-slate-500"
              }`}
            >
              SR
            </button>
            <button
              type="button"
              onClick={() => onToggleLang("ru")}
              className={`rounded-md px-2 py-1 transition ${
                lang === "ru" ? "bg-white text-brand-navy shadow-sm" : "text-slate-500"
              }`}
            >
              RU
            </button>
          </div>
        </div>
      </div>
    </header>
  );
}
