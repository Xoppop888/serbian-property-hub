import { Building, ExternalLink, Heart, MapPin, Maximize2 } from "lucide-react";
import { t } from "@/i18n/translations";
import { CurrencyCode, LanguageCode, PropertyCardItem } from "@/types/property";

interface PropertyCardProps {
  item: PropertyCardItem;
  lang: LanguageCode;
  currency: CurrencyCode;
  isFavorite: boolean;
  onToggleFavorite: (id: number) => void;
  onOpenDetail: (id: number) => void;
}

export function PropertyCard({
  item,
  lang,
  currency,
  isFavorite,
  onToggleFavorite,
  onOpenDetail,
}: PropertyCardProps) {
  const title = lang === "ru" && item.title_ru ? item.title_ru : item.title_sr;
  const description =
    lang === "ru" && item.description_short_ru
      ? item.description_short_ru
      : item.description_short_sr;

  const priceValue = currency === "EUR" ? item.price_eur : item.price_rsd;
  const formattedPrice = priceValue
    ? `${Number(priceValue).toLocaleString(lang === "ru" ? "ru-RU" : "sr-RS")} ${currency}`
    : "—";

  const cityName = item.location
    ? lang === "ru"
      ? item.location.city_name_ru
      : item.location.city_name_sr
    : "";
  const districtName = item.location
    ? lang === "ru"
      ? item.location.district_name_ru
      : item.location.district_name_sr
    : "";

  return (
    <article className="overflow-hidden rounded-2xl border border-slate-100 bg-white shadow-sm transition hover:shadow-md">
      <div className="relative h-48 w-full bg-slate-100">
        {item.primary_image_url ? (
          <img
            src={item.primary_image_url}
            alt={title}
            className="h-full w-full object-cover"
            loading="lazy"
          />
        ) : (
          <div className="flex h-full w-full items-center justify-center text-slate-400">
            <Building className="h-10 w-10" />
          </div>
        )}

        <div className="absolute left-3 top-3 flex gap-1.5">
          {item.is_new && (
            <span className="rounded-full bg-brand-green px-2.5 py-0.5 text-[11px] font-semibold text-white">
              {t(lang, "newBadge")}
            </span>
          )}
          {item.is_suspiciously_cheap && (
            <span className="rounded-full bg-amber-500 px-2.5 py-0.5 text-[11px] font-semibold text-white">
              {t(lang, "cheapBadge")}
            </span>
          )}
        </div>

        <button
          type="button"
          onClick={() => onToggleFavorite(item.id)}
          aria-label={t(lang, "addFavorite")}
          className="absolute right-3 top-3 flex h-9 w-9 items-center justify-center rounded-full bg-white/90 text-brand-navy shadow-sm backdrop-blur transition hover:scale-105"
        >
          <Heart
            className={`h-4 w-4 ${isFavorite ? "fill-brand-green text-brand-green" : "text-slate-600"}`}
          />
        </button>
      </div>

      <div className="p-4">
        <div className="flex items-baseline justify-between gap-2">
          <p className="text-xl font-bold text-brand-navy">{formattedPrice}</p>
          {item.source_name && (
            <span className="rounded-md bg-brand-surface px-2 py-0.5 text-[11px] font-medium text-slate-500">
              {item.source_name}
            </span>
          )}
        </div>

        <h3 className="mt-1 line-clamp-2 text-sm font-semibold text-brand-navy">{title}</h3>

        {(cityName || districtName) && (
          <p className="mt-1.5 flex items-center gap-1 text-xs text-slate-500">
            <MapPin className="h-3.5 w-3.5 shrink-0 text-brand-green" />
            <span>{[cityName, districtName].filter(Boolean).join(", ")}</span>
          </p>
        )}

        <div className="mt-3 flex flex-wrap gap-2 text-xs text-slate-600">
          {item.area_sqm && (
            <span className="inline-flex items-center gap-1 rounded-lg bg-brand-surface px-2.5 py-1 font-medium">
              <Maximize2 className="h-3 w-3 text-slate-400" />
              {item.area_sqm} m²
            </span>
          )}
          {item.rooms && (
            <span className="rounded-lg bg-brand-surface px-2.5 py-1 font-medium">
              {item.rooms} {lang === "ru" ? "комн." : "soba"}
            </span>
          )}
          {item.floor !== null && item.floor !== undefined && (
            <span className="rounded-lg bg-brand-surface px-2.5 py-1 font-medium">
              {t(lang, "floor")}: {item.floor}
              {item.total_floors ? `/${item.total_floors}` : ""}
            </span>
          )}
        </div>

        {description && (
          <p className="mt-2.5 line-clamp-2 text-xs leading-relaxed text-slate-600">{description}</p>
        )}

        <div className="mt-4 flex items-center gap-2">
          <button
            type="button"
            onClick={() => onOpenDetail(item.id)}
            className="flex-1 rounded-xl bg-brand-navy px-3 py-2 text-xs font-semibold text-white transition hover:bg-slate-800"
          >
            {t(lang, "details")}
          </button>

          {item.external_url && (
            <a
              href={item.external_url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-1 rounded-xl border border-slate-200 px-3 py-2 text-xs font-semibold text-brand-navy transition hover:bg-slate-50"
            >
              <span>{t(lang, "originalListing")}</span>
              <ExternalLink className="h-3.5 w-3.5" />
            </a>
          )}
        </div>
      </div>
    </article>
  );
}
