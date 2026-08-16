export const PORTFOLIO_CURRENCY = "USD";

export function formatMoney(value: number, currency = PORTFOLIO_CURRENCY): string {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency,
    maximumFractionDigits: 2,
  }).format(value);
}
