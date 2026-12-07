import { useState } from "react";
import { AlertTriangle, ExternalLink, Heart, Languages, X } from "lucide-react";
import { t } from "@/i18n/translations";
import { reportProperty } from "@/services/api";
import { CurrencyCode, LanguageCode, PropertyDetailItem } from "@/types/property";

interface PropertyDetailModalProps {
  detail: PropertyDetailItem | null;
  lang: LanguageCode;
  currency: CurrencyCode;
  isFavorite: boolean;
  telegramId: number | null;
  onToggleFavorite: (id: number) => void;
  onClose: () => void;
}

export function PropertyDetailModal({
  detail,
  lang,
  currency,
  isFavorite,
  telegramId,
  onToggleFavorite,
  onClose,
}: PropertyDetailModalProps) {
  const [showOriginalSr, setShowOriginalSr] = useState(lang === "sr");
  const [reported, setReported] = useState(false);

  if (!detail) return null;

  const primaryListing = detail.listings[0];
  const ruTranslation = primaryListing?.translations.find((tr) => tr.language === "ru");

  const displayTitle =
    !showOriginalSr && ruTranslation ? ruTranslation.title : primaryListing?.title_sr ?? "";
  const displayDesc =
    !showOriginalSr && ruTranslation
      ? ruTranslation.description
      : primaryListing?.description_sr;

  const priceVal = currency === "EUR" ? detail.price_eur : detail.price_rsd;
  const formattedPrice = priceVal
    ? `${Number(priceVal).toLocaleString(lang === "ru" ? "ru-RU" : "sr-RS")} ${currency}`
    : "—";

  const handleReport = async () => {
    try {
      await reportProperty(detail.id, "Outdated or inaccurate listing", telegramId);
      setReported(true);
    } catch {
      // Ignore transient error in UI
    }
  };

  return (
    <div className="fixed inset-0 z-50 overflow-y-auto bg-white">
      <div className="mx-auto max-w-2xl pb-12">
        <div className="sticky top-0 z-10 flex items-center justify-between border-b border-slate-100 bg-white/95 px-4 py-3 backdrop-blur">
          <button
            type="button"
            onClick={onClose}
            className="rounded-full bg-slate-100 p-2 text-brand-navy"
          >
            <X className="h-5 w-5" />
          </button>

          <button
            type="button"
            onClick={() => onToggleFavorite(detail.id)}
            className="inline-flex items-center gap-1.5 rounded-full bg-slate-100 px-3 py-1.5 text-xs font-semibold text-brand-navy"
          >
            <Heart
              className={`h-4 w-4 ${isFavorite ? "fill-brand-green text-brand-green" : ""}`}
            />
            {isFavorite ? t(lang, "removeFavorite") : t(lang, "addFavorite")}
          </button>
        </div>

        {detail.media.length > 0 && (
          <div className="flex snap-x overflow-x-auto bg-slate-100">
            {detail.media.map((m) => (
              <img
                key={m.id}
                src={m.url}
                alt={displayTitle}
                className="h-64 w-full shrink-0 snap-center object-cover"
              />
            ))}
          </div>
        )}

        <div className="space-y-5 p-4">
          <div>
            <p className="text-2xl font-bold text-brand-navy">{formattedPrice}</p>
            <h1 className="mt-1 text-lg font-semibold text-brand-navy">{displayTitle}</h1>
            {detail.address && <p className="mt-1 text-xs text-slate-500">{detail.address}</p>}
          </div>

          {ruTranslation && (
            <button
              type="button"
              onClick={() => setShowOriginalSr((prev) => !prev)}
              className="inline-flex items-center gap-1.5 rounded-xl bg-brand-surface px-3 py-2 text-xs font-semibold text-brand-navy"
            >
              <Languages className="h-4 w-4 text-brand-green" />
              {showOriginalSr ? t(lang, "showTranslationRu") : t(lang, "showOriginalSr")}
            </button>
          )}

          {displayDesc && (
            <div className="rounded-2xl bg-brand-surface p-4 text-sm leading-relaxed text-slate-700">
              {displayDesc}
            </div>
          )}

          {detail.features && (
            <div>
              <h2 className="mb-2 text-sm font-bold text-brand-navy">{t(lang, "features")}</h2>
              <div className="grid grid-cols-2 gap-2 text-xs">
                {detail.year_built && (
                  <div className="rounded-xl bg-brand-surface p-2.5">
                    <span className="text-slate-500">{t(lang, "yearBuilt")}: </span>
                    <span className="font-semibold">{detail.year_built}</span>
                  </div>
                )}
                {detail.features.heating && (
                  <div className="rounded-xl bg-brand-surface p-2.5">
                    <span className="text-slate-500">{t(lang, "heating")}: </span>
                    <span className="font-semibold">{detail.features.heating}</span>
                  </div>
                )}
                {detail.features.furnished !== null && (
                  <div className="rounded-xl bg-brand-surface p-2.5">
                    <span className="text-slate-500">{t(lang, "furnished")}: </span>
                    <span className="font-semibold">
                      {detail.features.furnished ? t(lang, "yes") : t(lang, "no")}
                    </span>
                  </div>
                )}
                {detail.features.parking !== null && (
                  <div className="rounded-xl bg-brand-surface p-2.5">
                    <span className="text-slate-500">{t(lang, "parking")}: </span>
                    <span className="font-semibold">
                      {detail.features.parking ? t(lang, "yes") : t(lang, "no")}
                    </span>
                  </div>
                )}
              </div>
            </div>
          )}

          {detail.price_history.length > 0 && (
            <div>
              <h2 className="mb-2 text-sm font-bold text-brand-navy">{t(lang, "priceHistory")}</h2>
              <div className="space-y-1.5">
                {detail.price_history.map((ph, idx) => (
                  <div
                    key={idx}
                    className="flex justify-between rounded-xl bg-brand-surface px-3 py-2 text-xs"
                  >
                    <span className="text-slate-500">
                      {new Date(ph.recorded_at).toLocaleDateString()}
                    </span>
                    <span className="font-semibold text-brand-navy">
                      {Number(ph.price).toLocaleString()} {ph.currency}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="flex flex-col gap-2 pt-2">
            {primaryListing?.external_url && (
              <a
                href={primaryListing.external_url}
                target="_blank"
                rel="noopener noreferrer"
                className="flex items-center justify-center gap-2 rounded-xl bg-brand-green px-4 py-3 text-sm font-semibold text-white"
              >
                <span>{t(lang, "originalListing")}</span>
                <ExternalLink className="h-4 w-4" />
              </a>
            )}

            <button
              type="button"
              onClick={handleReport}
              disabled={reported}
              className="flex items-center justify-center gap-1.5 rounded-xl border border-slate-200 px-4 py-2.5 text-xs font-semibold text-slate-600"
            >
              <AlertTriangle className="h-3.5 w-3.5" />
              {reported ? t(lang, "reportSent") : t(lang, "reportListing")}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
