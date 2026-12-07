import { Search } from "lucide-react";
import { PropertyCard } from "@/components/PropertyCard";
import { t } from "@/i18n/translations";
import {
  CurrencyCode,
  LanguageCode,
  LocationItem,
  PropertyCardItem,
} from "@/types/property";

interface HomePageProps {
  lang: LanguageCode;
  currency: CurrencyCode;
  popularCities: LocationItem[];
  latestProperties: PropertyCardItem[];
  favoriteIds: number[];
  loading: boolean;
  onSelectCity: (citySlug: string) => void;
  onGoSearch: () => void;
  onToggleFavorite: (id: number) => void;
  onOpenDetail: (id: number) => void;
}

export function HomePage({
  lang,
  currency,
  popularCities,
  latestProperties,
  favoriteIds,
  loading,
  onSelectCity,
  onGoSearch,
  onToggleFavorite,
  onOpenDetail,
}: HomePageProps) {
  return (
    <div className="space-y-6 pb-24">
      <button
        type="button"
        onClick={onGoSearch}
        className="flex w-full items-center gap-3 rounded-2xl border border-slate-200 bg-brand-surface px-4 py-3.5 text-left text-sm text-slate-500 transition hover:border-brand-green"
      >
        <Search className="h-4 w-4 text-brand-green" />
        <span>{t(lang, "searchPlaceholder")}</span>
      </button>

      {popularCities.length > 0 && (
        <section>
          <h2 className="mb-3 text-sm font-bold text-brand-navy">{t(lang, "popularCities")}</h2>
          <div className="flex flex-wrap gap-2">
            {popularCities.map((city) => (
              <button
                key={city.id}
                type="button"
                onClick={() => onSelectCity(city.city_slug)}
                className="rounded-xl bg-brand-surface px-3.5 py-2 text-xs font-semibold text-brand-navy transition hover:bg-brand-green hover:text-white"
              >
                {lang === "ru" ? city.city_name_ru : city.city_name_sr}
              </button>
            ))}
          </div>
        </section>
      )}

      <section>
        <h2 className="mb-3 text-sm font-bold text-brand-navy">{t(lang, "latestListings")}</h2>
        {loading ? (
          <p className="py-8 text-center text-sm text-slate-500">{t(lang, "loading")}</p>
        ) : latestProperties.length === 0 ? (
          <p className="rounded-2xl bg-brand-surface p-6 text-center text-sm text-slate-500">
            {t(lang, "noResults")}
          </p>
        ) : (
          <div className="grid gap-4">
            {latestProperties.map((item) => (
              <PropertyCard
                key={item.id}
                item={item}
                lang={lang}
                currency={currency}
                isFavorite={favoriteIds.includes(item.id)}
                onToggleFavorite={onToggleFavorite}
                onOpenDetail={onOpenDetail}
              />
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
