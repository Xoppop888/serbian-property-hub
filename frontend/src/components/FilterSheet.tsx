import { X } from "lucide-react";
import { t } from "@/i18n/translations";
import {
  LanguageCode,
  LocationItem,
  PropertyFilters,
  SourceItem,
} from "@/types/property";

interface FilterSheetProps {
  open: boolean;
  lang: LanguageCode;
  filters: PropertyFilters;
  cities: LocationItem[];
  sources: SourceItem[];
  onChange: (next: PropertyFilters) => void;
  onReset: () => void;
  onClose: () => void;
}

export function FilterSheet({
  open,
  lang,
  filters,
  cities,
  sources,
  onChange,
  onReset,
  onClose,
}: FilterSheetProps) {
  if (!open) return null;

  const toggleSource = (code: string) => {
    const current = filters.source_codes ?? [];
    const next = current.includes(code)
      ? current.filter((c) => c !== code)
      : [...current, code];
    onChange({ ...filters, source_codes: next, page: 1 });
  };

  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-slate-900/40 backdrop-blur-xs">
      <div className="max-h-[90vh] w-full max-w-2xl overflow-y-auto rounded-t-3xl bg-white p-5 shadow-xl">
        <div className="flex items-center justify-between border-b border-slate-100 pb-3">
          <h2 className="text-base font-bold text-brand-navy">{t(lang, "filters")}</h2>
          <button
            type="button"
            onClick={onClose}
            className="rounded-full p-1.5 text-slate-500 hover:bg-slate-100"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <div className="mt-4 space-y-4 text-sm">
          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-500">
              {t(lang, "dealType")}
            </label>
            <div className="grid grid-cols-3 gap-2">
              {(["", "sale", "rent"] as const).map((val) => (
                <button
                  key={val || "all"}
                  type="button"
                  onClick={() => onChange({ ...filters, deal_type: val, page: 1 })}
                  className={`rounded-xl py-2 text-xs font-semibold transition ${
                    (filters.deal_type ?? "") === val
                      ? "bg-brand-green text-white"
                      : "bg-brand-surface text-brand-navy"
                  }`}
                >
                  {val === "" ? t(lang, "all") : t(lang, val)}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-500">
              {t(lang, "propertyType")}
            </label>
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-5">
              {(["", "apartment", "house", "land", "commercial"] as const).map((val) => (
                <button
                  key={val || "all"}
                  type="button"
                  onClick={() => onChange({ ...filters, property_type: val, page: 1 })}
                  className={`rounded-xl px-2 py-2 text-xs font-semibold transition ${
                    (filters.property_type ?? "") === val
                      ? "bg-brand-green text-white"
                      : "bg-brand-surface text-brand-navy"
                  }`}
                >
                  {val === "" ? t(lang, "all") : t(lang, val)}
                </button>
              ))}
            </div>
          </div>

          <div>
            <label className="mb-1.5 block text-xs font-semibold text-slate-500">
              {t(lang, "city")}
            </label>
            <select
              value={filters.city_slug ?? ""}
              onChange={(e) => onChange({ ...filters, city_slug: e.target.value, page: 1 })}
              className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm text-brand-navy"
            >
              <option value="">{t(lang, "allCities")}</option>
              {cities.map((c) => (
                <option key={c.id} value={c.city_slug}>
                  {lang === "ru" ? c.city_name_ru : c.city_name_sr}
                </option>
              ))}
            </select>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-500">
                {t(lang, "priceFrom")} ({filters.currency})
              </label>
              <input
                type="number"
                value={filters.min_price ?? ""}
                onChange={(e) => onChange({ ...filters, min_price: e.target.value, page: 1 })}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                placeholder="0"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-500">
                {t(lang, "priceTo")} ({filters.currency})
              </label>
              <input
                type="number"
                value={filters.max_price ?? ""}
                onChange={(e) => onChange({ ...filters, max_price: e.target.value, page: 1 })}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
                placeholder="500000"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-500">
                {t(lang, "areaFrom")}
              </label>
              <input
                type="number"
                value={filters.min_area ?? ""}
                onChange={(e) => onChange({ ...filters, min_area: e.target.value, page: 1 })}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-500">
                {t(lang, "areaTo")}
              </label>
              <input
                type="number"
                value={filters.max_area ?? ""}
                onChange={(e) => onChange({ ...filters, max_area: e.target.value, page: 1 })}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-500">
                {t(lang, "rooms")}
              </label>
              <input
                type="number"
                step="0.5"
                value={filters.rooms ?? ""}
                onChange={(e) => onChange({ ...filters, rooms: e.target.value, page: 1 })}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="mb-1 block text-xs font-semibold text-slate-500">
                {t(lang, "sortBy")}
              </label>
              <select
                value={filters.sort_by}
                onChange={(e) =>
                  onChange({
                    ...filters,
                    sort_by: e.target.value as PropertyFilters["sort_by"],
                    page: 1,
                  })
                }
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm"
              >
                <option value="newest">{t(lang, "sortNewest")}</option>
                <option value="price_asc">{t(lang, "sortPriceAsc")}</option>
                <option value="price_desc">{t(lang, "sortPriceDesc")}</option>
              </select>
            </div>
          </div>

          <label className="flex items-center gap-2 text-xs font-medium text-brand-navy">
            <input
              type="checkbox"
              checked={Boolean(filters.new_only)}
              onChange={(e) => onChange({ ...filters, new_only: e.target.checked, page: 1 })}
              className="h-4 w-4 rounded accent-brand-green"
            />
            {t(lang, "onlyNew")}
          </label>

          {sources.length > 0 && (
            <div>
              <label className="mb-1.5 block text-xs font-semibold text-slate-500">
                {t(lang, "sources")}
              </label>
              <div className="flex flex-wrap gap-2">
                {sources.map((src) => {
                  const active = filters.source_codes?.includes(src.code);
                  return (
                    <button
                      key={src.code}
                      type="button"
                      onClick={() => toggleSource(src.code)}
                      className={`rounded-lg px-2.5 py-1 text-xs font-medium transition ${
                        active
                          ? "bg-brand-navy text-white"
                          : "bg-brand-surface text-slate-600"
                      }`}
                    >
                      {src.name}
                    </button>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        <div className="mt-6 flex gap-3 border-t border-slate-100 pt-4">
          <button
            type="button"
            onClick={onReset}
            className="flex-1 rounded-xl border border-slate-200 py-2.5 text-sm font-semibold text-brand-navy"
          >
            {t(lang, "resetFilters")}
          </button>
          <button
            type="button"
            onClick={onClose}
            className="flex-1 rounded-xl bg-brand-green py-2.5 text-sm font-semibold text-white"
          >
            {t(lang, "applyFilters")}
          </button>
        </div>
      </div>
    </div>
  );
}
