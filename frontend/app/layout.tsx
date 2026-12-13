import "./globals.css";
import Link from "next/link";
import type { ReactNode } from "react";

export const metadata = { title: "GFIC — Global Financial Intelligence Cockpit", description: "Crises 1980-2026, risques systémiques, scénarios 2027-2056" };

const NAV: [string, string, string][] = [
  ["01", "/", "Vue d'ensemble"], ["02", "/crises", "Atlas des crises"], ["03", "/debt", "Moniteur de la dette"],
  ["04", "/wealth", "Richesse & inégalités"], ["05", "/technology", "Technologie & productivité"], ["06", "/geopolitics", "Géopolitique"],
  ["07", "/countries", "Intelligence pays"], ["08", "/radar", "Radar systémique"], ["09", "/early-warning", "Alerte précoce"],
  ["10", "/stress-lab", "Laboratoire de stress"], ["11", "/scenarios", "Moteur 2056"], ["12", "/investment", "Intelligence d'investissement"],
];

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="fr">
      <body className="bg-zinc-950 text-zinc-200 antialiased">
        <div className="flex min-h-screen">
          <nav className="w-60 shrink-0 border-r border-zinc-800 bg-zinc-950 p-4 hidden md:block sticky top-0 h-screen overflow-y-auto">
            <div className="text-sm font-bold tracking-wide text-zinc-50">GFIC</div>
            <div className="text-[11px] text-zinc-500 mb-5">Global Financial Intelligence Cockpit</div>
            <ul className="space-y-0.5">
              {NAV.map(([n, href, label]) => (
                <li key={href}>
                  <Link href={href} className="flex gap-2 rounded px-2 py-1.5 text-[13px] text-zinc-300 hover:bg-zinc-800/70 hover:text-white">
                    <span className="font-mono text-zinc-500 text-[11px] pt-0.5">{n}</span>{label}
                  </Link>
                </li>
              ))}
            </ul>
            <p className="text-[10px] text-zinc-600 mt-6 leading-relaxed">Chaque chiffre porte son statut : observé, projection officielle, hypothèse, sortie de modèle ou manquant.</p>
          </nav>
          <main className="flex-1 min-w-0 p-5 lg:p-7">{children}</main>
        </div>
      </body>
    </html>
  );
}
