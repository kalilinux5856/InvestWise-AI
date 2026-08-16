import { useState } from "react";
import { formatMoney } from "../../utils/currency";

const futureValue = (principal: number, annualRate: number, years: number) => principal * (1 + annualRate / 100) ** years;
const sipValue = (monthly: number, annualRate: number, years: number) => {
  const months = years * 12;
  const rate = annualRate / 1200;
  return rate === 0 ? monthly * months : monthly * (((1 + rate) ** months - 1) / rate) * (1 + rate);
};

export function ReturnCalculators() {
  const [lump, setLump] = useState({ amount: "10000", rate: "12", years: "5" });
  const [sip, setSip] = useState({ amount: "500", rate: "12", years: "10" });
  const lumpAmount = Number(lump.amount); const lumpFuture = futureValue(lumpAmount, Number(lump.rate), Number(lump.years));
  const sipAmount = Number(sip.amount); const sipInvested = sipAmount * Number(sip.years) * 12; const sipFuture = sipValue(sipAmount, Number(sip.rate), Number(sip.years));
  const input = (value: string, change: (value: string) => void) => <input type="number" min="0" step="any" value={value} onChange={(event) => change(event.target.value)} />;
  return <section className="dashboard"><div className="dashboard-panel"><div className="panel-header"><div><p className="section-label">PLANNING TOOLS</p><h2>Return calculators</h2></div></div><div className="calculator-grid"><div><h3>Lump-sum investment</h3><label>Investment {input(lump.amount, (value) => setLump((current) => ({ ...current, amount: value })))}</label><label>Expected annual return (%) {input(lump.rate, (value) => setLump((current) => ({ ...current, rate: value })))}</label><label>Duration (years) {input(lump.years, (value) => setLump((current) => ({ ...current, years: value })))}</label><strong>Estimated value: {formatMoney(lumpFuture)}</strong><span>Estimated gain: {formatMoney(lumpFuture - lumpAmount)}</span></div><div><h3>Monthly SIP</h3><label>Monthly investment {input(sip.amount, (value) => setSip((current) => ({ ...current, amount: value })))}</label><label>Expected annual return (%) {input(sip.rate, (value) => setSip((current) => ({ ...current, rate: value })))}</label><label>Duration (years) {input(sip.years, (value) => setSip((current) => ({ ...current, years: value })))}</label><strong>Estimated value: {formatMoney(sipFuture)}</strong><span>Invested: {formatMoney(sipInvested)} · Gain: {formatMoney(sipFuture - sipInvested)}</span></div></div></div></section>;
}
