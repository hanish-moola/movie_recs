import { createContext, useContext, useEffect, PropsWithChildren } from "react";
import posthog from "posthog-js";
import { useAuth } from "./AuthContext";

type AnalyticsContextType = {
  trackEvent: (name: string, properties?: Record<string, unknown>) => void;
};

const AnalyticsContext = createContext<AnalyticsContextType | null>(null);

const POSTHOG_KEY = import.meta.env.VITE_POSTHOG_KEY as string | undefined;
const POSTHOG_HOST = (import.meta.env.VITE_POSTHOG_HOST as string | undefined) || "https://app.posthog.com";

export function AnalyticsProvider({ children }: PropsWithChildren) {
  const { user, isAuthenticated } = useAuth();

  // Initialize PostHog
  useEffect(() => {
    if (POSTHOG_KEY) {
      posthog.init(POSTHOG_KEY, {
        api_host: POSTHOG_HOST,
        capture_pageview: true,
        capture_pageleave: true,
        autocapture: true,
      });
    }
  }, []);

  // Identify user when authenticated
  useEffect(() => {
    if (!POSTHOG_KEY) return;

    if (isAuthenticated && user) {
      posthog.identify(String(user.id), {
        username: user.username,
        email: user.email,
      });
    } else {
      posthog.reset();
    }
  }, [isAuthenticated, user]);

  const trackEvent = (name: string, properties?: Record<string, unknown>) => {
    if (POSTHOG_KEY) {
      posthog.capture(name, properties);
    }
    // Always log in dev for debugging
    if (import.meta.env.DEV) {
      console.info(`[analytics] ${name}`, properties ?? {});
    }
  };

  return (
    <AnalyticsContext.Provider value={{ trackEvent }}>
      {children}
    </AnalyticsContext.Provider>
  );
}

export function useAnalytics() {
  const context = useContext(AnalyticsContext);
  if (!context) {
    throw new Error("useAnalytics must be used within AnalyticsProvider");
  }
  return context;
}
