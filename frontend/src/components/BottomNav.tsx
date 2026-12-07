import { Heart, Home, Search, User } from "lucide-react";
import { t } from "@/i18n/translations";
import { LanguageCode } from "@/types/property";

export type AppTab = "home" | "search" | "favorites" | "profile";

interface BottomNavProps {
  activeTab: AppTab;
  lang: LanguageCode;
  favoritesCount: number;
  onSelectTab: (tab: AppTab) => void;
}

export function BottomNav({ activeTab, lang, favoritesCount, onSelectTab }: BottomNavProps) {
  const items: { id: AppTab; label: string; icon: typeof Home; badge?: number }[] = [
    { id: "home", label: t(lang, "navHome"), icon: Home },
    { id: "search", label: t(lang, "navSearch"), icon: Search },
    { id: "favorites", label: t(lang, "navFavorites"), icon: Heart, badge: favoritesCount },
    { id: "profile", label: t(lang, "navProfile"), icon: User },
  ];

  return (
    <nav className="fixed bottom-0 left-0 right-0 z-30 border-t border-slate-100 bg-white/95 backdrop-blur">
      <div className="mx-auto grid max-w-2xl grid-cols-4">
        {items.map((item) => {
          const Icon = item.icon;
          const active = activeTab === item.id;
          return (
            <button
              key={item.id}
              type="button"
              onClick={() => onSelectTab(item.id)}
              className={`relative flex flex-col items-center gap-1 py-2.5 text-[11px] font-medium transition ${
                active ? "text-brand-green" : "text-slate-500 hover:text-brand-navy"
              }`}
            >
              <div className="relative">
                <Icon className="h-5 w-5" />
                {item.badge !== undefined && item.badge > 0 && (
                  <span className="absolute -right-2 -top-1 flex h-4 min-w-4 items-center justify-center rounded-full bg-brand-green px-1 text-[10px] font-bold text-white">
                    {item.badge}
                  </span>
                )}
              </div>
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>
    </nav>
  );
}
