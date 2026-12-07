import { useEffect, useState } from "react";
import WebApp from "@twa-dev/sdk";

export function useTelegram() {
  const [initData, setInitData] = useState<string>("");
  const [telegramId, setTelegramId] = useState<number | null>(null);

  useEffect(() => {
    try {
      WebApp.ready();
      WebApp.expand();
      if (WebApp.initData) {
        setInitData(WebApp.initData);
      }
      if (WebApp.initDataUnsafe?.user?.id) {
        setTelegramId(WebApp.initDataUnsafe.user.id);
      }
    } catch {
      // Running outside Telegram WebView (local browser preview)
    }
  }, []);

  return { initData, telegramId, webApp: WebApp };
}
