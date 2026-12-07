import { useEffect, useState } from "react";
import { AppTab, BottomNav } from "@/components/BottomNav";
import { FilterSheet } from "@/components/FilterSheet";
import { Header } from "@/components/Header";
import { PropertyDetailModal } from "@/components/PropertyDetailModal";
import { useTelegram } from "@/hooks/useTelegram";
import { FavoritesPage } from "@/pages/FavoritesPage";
import { HomePage } from "@/pages/HomePage";
import { ProfilePage } from "@/pages/ProfilePage";
import { SearchPage } from "@/pages/SearchPage";
import {
  authenticateTelegram,
  deleteAccount,
  fetchLocations,
  fetchProperties,
  fetchPropertyDetail,
  fetchSources,
  setAuthToken,
  updatePreferences,
} from "@/services/api";
import {
  CurrencyCode,
  LanguageCode,
  LocationItem,
  PropertyCardItem,
  PropertyDetailItem,
  PropertyFilters,
  SourceItem,
  UserPreferences,
} from "@/types/property";

const INITIAL_FILTERS: PropertyFilters = {
  deal_type: "",
  property_type: "",
  city_slug: "",
  currency: "EUR",
  sort_by: "newest",
  page: 1,
};

export default function App() {
  const { initData, telegramId } = useTelegram();
  const [activeTab, setActiveTab] = useState<AppTab>("home");
  const [lang, setLang] = useState<LanguageCode>("sr");
  const [currency, setCurrency] = useState<CurrencyCode>("EUR");
  const [preferences, setPreferences] = useState<UserPreferences>({
    language: "sr",
    preferred_currency: "EUR",
    notifications_enabled: true,
    price_drop_alerts: true,
    new_listing_alerts: true,
    city_alerts: false,
  });

  const [cities, setCities] = useState<LocationItem[]>([]);
  const [sources, setSources] = useState<SourceItem[]>([]);
  const [items, setItems] = useState<PropertyCardItem[]>([]);
  const [total, setTotal] = useState(0);
  const [filters, setFilters] = useState<PropertyFilters>(INITIAL_FILTERS);
  const [filtersOpen, setFiltersOpen] = useState(false);
  const [loading, setLoading] = useState(false);
  const [selectedDetail, setSelectedDetail] = useState<PropertyDetailItem | null>(null);
  const [favoriteIds, setFavoriteIds] = useState<number[]>(() => {
    try {
      const raw = localStorage.getItem("sph_favorites");
      return raw ? (JSON.parse(raw) as number[]) : [];
    } catch {
      return [];
    }
  });

  useEffect(() => {
    if (!initData) return;
    authenticateTelegram(initData)
      .then((res) => {
        setAuthToken(res.access_token);
        if (res.user.preferences) {
          setPreferences(res.user.preferences);
          setLang(res.user.preferences.language);
          setCurrency(res.user.preferences.preferred_currency);
        }
      })
      .catch(() => {
        // Fallback to unauthenticated public browsing
      });
  }, [initData]);

  useEffect(() => {
    fetchLocations(false).then(setCities).catch(() => setCities([]));
    fetchSources().then(setSources).catch(() => setSources([]));
  }, []);

  useEffect(() => {
    setLoading(true);
    fetchProperties({ ...filters, currency })
      .then((res) => {
        setItems(res.items);
        setTotal(res.total);
      })
      .catch(() => {
        setItems([]);
        setTotal(0);
      })
      .finally(() => setLoading(false));
  }, [filters, currency]);

  const handleLanguageChange = (nextLang: LanguageCode) => {
    setLang(nextLang);
    setPreferences((prev) => ({ ...prev, language: nextLang }));
    if (initData) {
      updatePreferences({ language: nextLang }).catch(() => {});
    }
  };

  const handleCurrencyChange = (nextCurrency: CurrencyCode) => {
    setCurrency(nextCurrency);
    setPreferences((prev) => ({ ...prev, preferred_currency: nextCurrency }));
    if (initData) {
      updatePreferences({ preferred_currency: nextCurrency }).catch(() => {});
    }
  };

  const handleToggleFavorite = (id: number) => {
    setFavoriteIds((prev) => {
      const next = prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id];
      localStorage.setItem("sph_favorites", JSON.stringify(next));
      return next;
    });
  };

  const handleOpenDetail = (id: number) => {
    fetchPropertyDetail(id)
      .then(setSelectedDetail)
      .catch(() => {});
  };

  const handleUpdatePreference = (patch: Partial<UserPreferences>) => {
    setPreferences((prev) => ({ ...prev, ...patch }));
    if (initData) {
      updatePreferences(patch).catch(() => {});
    }
  };

  const handleDeleteAccount = () => {
    deleteAccount()
      .then(() => {
        setAuthToken(null);
        setActiveTab("home");
      })
      .catch(() => {});
  };

  const popularCities = cities.filter((c) => c.is_popular);

  return (
    <div className="min-h-screen bg-white text-brand-navy">
      <Header
        lang={lang}
        currency={currency}
        onToggleLang={handleLanguageChange}
        onToggleCurrency={handleCurrencyChange}
      />

      <main className="mx-auto max-w-2xl px-4 pt-4">
        {activeTab === "home" && (
          <HomePage
            lang={lang}
            currency={currency}
            popularCities={popularCities}
            latestProperties={items}
            favoriteIds={favoriteIds}
            loading={loading}
            onSelectCity={(citySlug) => {
              setFilters((prev) => ({ ...prev, city_slug: citySlug, page: 1 }));
              setActiveTab("search");
            }}
            onGoSearch={() => setActiveTab("search")}
            onToggleFavorite={handleToggleFavorite}
            onOpenDetail={handleOpenDetail}
          />
        )}

        {activeTab === "search" && (
          <SearchPage
            lang={lang}
            currency={currency}
            filters={filters}
            items={items}
            total={total}
            favoriteIds={favoriteIds}
            loading={loading}
            onOpenFilters={() => setFiltersOpen(true)}
            onPageChange={(page) => setFilters((prev) => ({ ...prev, page }))}
            onToggleFavorite={handleToggleFavorite}
            onOpenDetail={handleOpenDetail}
          />
        )}

        {activeTab === "favorites" && (
          <FavoritesPage
            lang={lang}
            currency={currency}
            items={items}
            favoriteIds={favoriteIds}
            onToggleFavorite={handleToggleFavorite}
            onOpenDetail={handleOpenDetail}
          />
        )}

        {activeTab === "profile" && (
          <ProfilePage
            lang={lang}
            currency={currency}
            telegramId={telegramId}
            preferences={preferences}
            onChangeLanguage={handleLanguageChange}
            onChangeCurrency={handleCurrencyChange}
            onUpdatePreference={handleUpdatePreference}
            onDeleteAccount={handleDeleteAccount}
          />
        )}
      </main>

      <BottomNav
        activeTab={activeTab}
        lang={lang}
        favoritesCount={favoriteIds.length}
        onSelectTab={setActiveTab}
      />

      <FilterSheet
        open={filtersOpen}
        lang={lang}
        filters={filters}
        cities={cities}
        sources={sources}
        onChange={setFilters}
        onReset={() => setFilters(INITIAL_FILTERS)}
        onClose={() => setFiltersOpen(false)}
      />

      <PropertyDetailModal
        detail={selectedDetail}
        lang={lang}
        currency={currency}
        isFavorite={selectedDetail ? favoriteIds.includes(selectedDetail.id) : false}
        telegramId={telegramId}
        onToggleFavorite={handleToggleFavorite}
        onClose={() => setSelectedDetail(null)}
      />
    </div>
  );
}
