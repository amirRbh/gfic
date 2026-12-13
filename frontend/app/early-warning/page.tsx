"use client";
import { Card, Grid, Loading, Missing, PageTitle } from "@/components/ui";
import { useApi } from "@/lib/api";
import type { Row } from "@/lib/outputs";

export default function EarlyWarning() {
  const bt = useApi<Row>("/backtest");
  return (
    <>
      <PageTitle n="09" title="Système d'alerte précoce" lead="Probabilité de début de crise à 12, 24 et 36 mois. Logit, forêt aléatoire, XGBoost et modèle de survie, comparés à un benchmark simple (écart de crédit BIS). Un modèle qui ne bat pas le benchmark hors échantillon n'est pas déployé." />
      <Grid>
        <Card title="Résultats du backtest walk-forward" meta={{ unit: "AUC, Brier, précision, rappel, bruit/signal", period: "1995-2025", source: "scripts/run_backtest.py", status: bt.data?.status === "missing_data" ? "missing" : "model_output" }}>
          {!bt.data ? <Loading error={bt.error} /> : bt.data.status === "missing_data" ? (
            <Missing what="backtest historique" why={(bt.data.problems as string[]).join(" ")} next="déposer la base Laeven & Valencia et ingérer BIS/FMI/Banque mondiale, puis `make backtest`." />
          ) : (
            <pre className="text-[11px] overflow-auto max-h-96">{JSON.stringify(bt.data, null, 1)}</pre>
          )}
        </Card>
        <Card title="Protocole (implémenté et testé)">
          <ul className="text-xs text-zinc-300 space-y-1.5 list-disc pl-4">
            <li>Cible : début de crise Laeven & Valencia (2018) dans les h années ; années de crise et deux années suivantes exclues.</li>
            <li>Variables décalées de leur délai de publication ; millésimes historiques utilisés quand la source les fournit (ALFRED, éditions du WEO).</li>
            <li>Entraînement uniquement sur les cibles déjà observées à la date de prévision (test automatisé d'absence de fuite).</li>
            <li>Seuil d'alerte : minimisation de la perte d'Alessi-Detken (μ = 0,5) ; métriques : AUC, Brier, précision, rappel, ratio bruit/signal, calibration par déciles.</li>
            <li>Déploiement seulement si le modèle bat l'écart de crédit en AUC et la fréquence naïve en Brier.</li>
          </ul>
        </Card>
      </Grid>
    </>
  );
}
