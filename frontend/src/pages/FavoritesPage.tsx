import { PropertyCard } from "@/components/PropertyCard";
import { t } from "@/i18n/translations";
import { CurrencyCode, LanguageCode, PropertyCardItem } from "@/types/property";

interface FavoritesPageProps {
  lang: LanguageCode;
  currency: CurrencyCode;
  items: PropertyCardItem[];
  favoriteIds: number[];
  onToggleFavorite: (id: number) => void;
  onOpenDetail: (id: number) => void;
}

export function FavoritesPage({
  lang,
  currency,
  items,
  favoriteIds,
  onToggleFavorite,
  onOpenDetail,
}: FavoritesPageProps) {
  const savedItems = items.filter((item) => favoriteIds.includes(item.id));

  return (
    <div className="space-y-4 pb-24">
      <h2 className="text-base font-bold text-brand-navy">{t(lang, "navFavorites")}</h2>
      {savedItems.length === 0 ? (
        <p className="rounded-2xl bg-brand-surface p-6 text-center text-sm text-slate-500">
          {t(lang, "noFavorites")}
        </p>
      ) : (
        <div className="grid gap-4">
          {savedItems.map((item) => (
            <PropertyCard
              key={item.id}
              item={item}
              lang={lang}
              currency={currency}
              isFavorite={true}
              onToggleFavorite={onToggleFavorite}
              onOpenDetail={onOpenDetail}
            />
          ))}
        </div>
      )}
    </div>
  );
}
