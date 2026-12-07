export type LanguageCode = "sr" | "ru";
export type DealType = "sale" | "rent";
export type PropertyType = "apartment" | "house" | "land" | "commercial";
export type CurrencyCode = "EUR" | "RSD";

export interface LocationItem {
  id: number;
  city_slug: string;
  city_name_sr: string;
  city_name_ru: string;
  district_slug?: string | null;
  district_name_sr?: string | null;
  district_name_ru?: string | null;
  is_popular: boolean;
}

export interface SourceItem {
  id: number;
  code: string;
  name: string;
  base_url: string;
  is_enabled: boolean;
}

export interface PropertyCardItem {
  id: number;
  deal_type: DealType;
  property_type: PropertyType;
  title_sr: string;
  title_ru?: string | null;
  description_short_sr?: string | null;
  description_short_ru?: string | null;
  price_eur?: number | null;
  price_rsd?: number | null;
  currency: CurrencyCode;
  area_sqm?: number | null;
  rooms?: number | null;
  floor?: number | null;
  total_floors?: number | null;
  location?: LocationItem | null;
  primary_image_url?: string | null;
  source_name?: string | null;
  external_url?: string | null;
  published_at?: string | null;
  is_suspiciously_cheap: boolean;
  is_new: boolean;
}

export interface TranslationItem {
  language: LanguageCode;
  title: string;
  description?: string | null;
  features_summary?: string | null;
  is_verified: boolean;
}

export interface ListingSummaryItem {
  id: number;
  source_code: string;
  source_name: string;
  external_id: string;
  external_url: string;
  title_sr: string;
  description_sr?: string | null;
  price?: number | null;
  currency: CurrencyCode;
  published_at?: string | null;
  translations: TranslationItem[];
}

export interface PropertyDetailItem {
  id: number;
  deal_type: DealType;
  property_type: PropertyType;
  address?: string | null;
  latitude?: number | null;
  longitude?: number | null;
  price_eur?: number | null;
  price_rsd?: number | null;
  currency: CurrencyCode;
  area_sqm?: number | null;
  rooms?: number | null;
  floor?: number | null;
  total_floors?: number | null;
  year_built?: number | null;
  is_suspiciously_cheap: boolean;
  location?: LocationItem | null;
  features?: {
    condition?: string | null;
    furnished?: boolean | null;
    heating?: string | null;
    parking?: boolean | null;
    terrace_balcony?: boolean | null;
    elevator?: boolean | null;
    air_conditioning?: boolean | null;
  } | null;
  media: { id: number; url: string; sort_order: number; is_primary: boolean }[];
  listings: ListingSummaryItem[];
  price_history: { price: number; currency: CurrencyCode; recorded_at: string }[];
  similar_properties: PropertyCardItem[];
}

export interface UserPreferences {
  language: LanguageCode;
  preferred_currency: CurrencyCode;
  notifications_enabled: boolean;
  price_drop_alerts: boolean;
  new_listing_alerts: boolean;
  city_alerts: boolean;
}

export interface UserProfile {
  id: number;
  telegram_id: number;
  username?: string | null;
  first_name?: string | null;
  last_name?: string | null;
  role: string;
  preferences?: UserPreferences | null;
}

export interface PropertyFilters {
  deal_type?: DealType | "";
  property_type?: PropertyType | "";
  city_slug?: string;
  district_slug?: string;
  min_price?: string;
  max_price?: string;
  currency: CurrencyCode;
  min_area?: string;
  max_area?: string;
  rooms?: string;
  new_only?: boolean;
  source_codes?: string[];
  sort_by: "newest" | "price_asc" | "price_desc";
  page: number;
}
