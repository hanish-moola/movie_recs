export type AnalyticsEvent = {
  name: string;
  payload?: Record<string, unknown>;
};

export const trackEvent = ({ name, payload }: AnalyticsEvent) => {
  if (import.meta.env.DEV) {
    // Simple dev hook until analytics backend is wired.
    console.info(`[analytics] ${name}`, payload ?? {});
  }
};
