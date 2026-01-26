import posthog from "posthog-js";

export type AnalyticsEvent = {
  name: string;
  payload?: Record<string, unknown>;
};

const POSTHOG_KEY = import.meta.env.VITE_POSTHOG_KEY as string | undefined;

export const trackEvent = ({ name, payload }: AnalyticsEvent) => {
  // Send to PostHog if configured
  if (POSTHOG_KEY) {
    posthog.capture(name, payload);
  }

  // Always log in dev for debugging
  if (import.meta.env.DEV) {
    console.info(`[analytics] ${name}`, payload ?? {});
  }
};
