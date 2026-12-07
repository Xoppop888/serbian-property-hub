import { SlidersHorizontal } from "lucide-react";
import { PropertyCard } from "@/components/PropertyCard";
import { t } from "@/i18n/translations";
import {
  CurrencyCode,
  LanguageCode,
  PropertyCardItem,
  PropertyFilters,
} from "@/types/property";

interface SearchPageProps {
  lang: LanguageCode;
  currency: CurrencyCode;
  filters: PropertyFilters;
  items: PropertyCardItem[];
  total: number;
  favoriteIds: number[];
  loading: boolean;
  onOpenFilters: () => void;
  onPageChange: (page: number) => void;
  onToggleFavorite: (id: number) => void;
  onOpenDetail: (id: number) => void;
}

export function SearchPage({
  lang,
  currency,
  filters,
  items,
  total,
  favoriteIds,
  loading,
  onOpenFilters,
  onPageChange,
  onToggleFavorite,
  onOpenDetail,
}: SearchPageProps) {
  return (
    <div className="space-y-4 pb-24">
      <div className="flex items-center justify-between">
        <p className="text-xs font-semibold text-slate-500">
          {total} {lang === "ru" ? "объектов" : "oglasa"}
        </p>

        <button
          type="button"
          onClick={onOpenFilters}
          className="inline-flex items-center gap-1.5 rounded-xl bg-brand-navy px-3.5 py-2 text-xs font-semibold text-white"
        >
          <SlidersHorizontal className="h-3.5 w-3.5" />
          {t(lang, "filters")}
        </button>
      </div>

      {loading ? (
        <p className="py-8 text-center text-sm text-slate-500">{t(lang, "loading")}</p>
      ) : items.length === 0 ? (
        <p className="rounded-2xl bg-brand-surface p-6 text-center text-sm text-slate-500">
          {t(lang, "noResults")}
        </p>
      ) : (
        <div className="grid gap-4">
          {items.map((item) => (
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

      {total > 20 && (
        <div className="flex justify-center gap-2 pt-2">
          <button
            type="button"
            disabled={filters.page <= 1}
            onClick={() => onPageChange(filters.page - 1)}
            className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold disabled:opacity-40"
          >
            ←
          </button>
          <span className="px-3 py-1.5 text-xs font-semibold text-brand-navy">
            {filters.page}
          </span>
          <button
            type="button"
            disabled={items.length < 20}
            onClick={() => onPageChange(filters.page + 1)}
            className="rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-semibold disabled:opacity-40"
          >
            →
          </button>
        </div>
      )}
    </div>
  );
}
