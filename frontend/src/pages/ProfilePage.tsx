import { Trash2 } from "lucide-react";
import { t } from "@/i18n/translations";
import { CurrencyCode, LanguageCode, UserPreferences } from "@/types/property";

interface ProfilePageProps {
  lang: LanguageCode;
  currency: CurrencyCode;
  telegramId: number | null;
  preferences: UserPreferences;
  onChangeLanguage: (lang: LanguageCode) => void;
  onChangeCurrency: (currency: CurrencyCode) => void;
  onUpdatePreference: (patch: Partial<UserPreferences>) => void;
  onDeleteAccount: () => void;
}

export function ProfilePage({
  lang,
  currency,
  telegramId,
  preferences,
  onChangeLanguage,
  onChangeCurrency,
  onUpdatePreference,
  onDeleteAccount,
}: ProfilePageProps) {
  return (
    <div className="space-y-5 pb-24">
      <h2 className="text-base font-bold text-brand-navy">{t(lang, "profileTitle")}</h2>

      <div className="rounded-2xl bg-brand-surface p-4">
        <p className="text-xs text-slate-500">{t(lang, "telegramId")}</p>
        <p className="mt-1 font-mono text-sm font-semibold text-brand-navy">
          {telegramId ?? "Guest Preview"}
        </p>
      </div>

      <div className="space-y-3 rounded-2xl bg-brand-surface p-4">
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-brand-navy">{t(lang, "languageLabel")}</span>
          <div className="flex gap-1 rounded-lg bg-white p-1 text-xs font-semibold">
            <button
              type="button"
              onClick={() => onChangeLanguage("sr")}
              className={`rounded-md px-2.5 py-1 ${
                lang === "sr" ? "bg-brand-green text-white" : "text-slate-600"
              }`}
            >
              SR
            </button>
            <button
              type="button"
              onClick={() => onChangeLanguage("ru")}
              className={`rounded-md px-2.5 py-1 ${
                lang === "ru" ? "bg-brand-green text-white" : "text-slate-600"
              }`}
            >
              RU
            </button>
          </div>
        </div>

        <div className="flex items-center justify-between">
          <span className="text-sm font-medium text-brand-navy">{t(lang, "currencyLabel")}</span>
          <div className="flex gap-1 rounded-lg bg-white p-1 text-xs font-semibold">
            {(["EUR", "RSD"] as const).map((curr) => (
              <button
                key={curr}
                type="button"
                onClick={() => onChangeCurrency(curr)}
                className={`rounded-md px-2.5 py-1 ${
                  currency === curr ? "bg-brand-green text-white" : "text-slate-600"
                }`}
              >
                {curr}
              </button>
            ))}
          </div>
        </div>
      </div>

      <div className="space-y-3 rounded-2xl bg-brand-surface p-4">
        <p className="text-xs font-bold uppercase tracking-wide text-slate-500">
          {t(lang, "notificationsLabel")}
        </p>

        {(
          [
            ["notifications_enabled", "notifAll"],
            ["price_drop_alerts", "notifPriceDrop"],
            ["new_listing_alerts", "notifNewListings"],
            ["city_alerts", "notifCity"],
          ] as const
        ).map(([field, labelKey]) => (
          <label key={field} className="flex items-center justify-between text-sm text-brand-navy">
            <span>{t(lang, labelKey)}</span>
            <input
              type="checkbox"
              checked={preferences[field]}
              onChange={(e) => onUpdatePreference({ [field]: e.target.checked })}
              className="h-4 w-4 rounded accent-brand-green"
            />
          </label>
        ))}
      </div>

      {telegramId && (
        <button
          type="button"
          onClick={onDeleteAccount}
          className="flex w-full items-center justify-center gap-2 rounded-2xl border border-red-200 py-3 text-xs font-semibold text-red-600 transition hover:bg-red-50"
        >
          <Trash2 className="h-4 w-4" />
          {t(lang, "deleteAccount")}
        </button>
      )}
    </div>
  );
}
