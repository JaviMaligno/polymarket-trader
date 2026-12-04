# Polymarket Trading System

## Overview

Automated trading system for Polymarket prediction markets. Uses signal generation, optimization, and automated execution for paper trading.

## Architecture

```
polymarket-trader/
├── packages/
│   ├── signals/          # Signal generators (momentum, mean_reversion, OFI, etc.)
│   ├── data-collector/   # Market data collection service
│   ├── dashboard/        # API server + frontend + trading execution
│   ├── trader/           # Trading engine (paper trading)
│   ├── optimizer/        # Bayesian optimization for signal weights
│   └── backtest/         # Backtesting framework
└── scripts/              # Utility scripts for operations
```

## Deployment

- **Quant stack stopped since 2026-06-24** (no cost-surviving edge): GCP VM `polymarket-vm`
  stopped (disk + static IP `polymarket-vm-ip` kept); the crons of daily-trade-review-claude,
  edge-research-weekly, flb-monitor and flb-shadow-snapshot and the push trigger of deploy-gcp are
  commented out. The only live pipeline is `agent-trader-weekly.yml` (see
  `docs/agent-trader-review/REVIEW-LOG.md`). To revive: `gcloud compute instances start
  polymarket-vm --zone=us-east1-b`, uncomment the schedules and the deploy push trigger, redeploy.
  The rest of this section describes the stack as it ran.
- Init migrations (`packages/data-collector/src/database/init/`) run only when the volume is
  first created. A new table also needs `CREATE TABLE IF NOT EXISTS` at service startup (it bit
  `shadow_trades`, `generator_predictions` and `flb_positions`, Apr-Jun 2026).
- **GCP VM**: e2-micro (1GB RAM) running TimescaleDB + data-collector + dashboard-api
- **Database**: Timescale Cloud (external)
- **CI/CD**: GitHub Actions builds Docker images, pushes to GHCR, deploys to GCP
- **Images**: ghcr.io/javimaligno/polymarket-trader/{dashboard-api,data-collector}

### Docker Commands (on GCP VM)

```bash
# SSH into VM
gcloud compute ssh polymarket-vm --zone=us-east1-b

# View logs
docker compose -f docker-compose.gcp.yml logs -f dashboard-api
docker compose -f docker-compose.gcp.yml logs -f data-collector

# Restart services
docker compose -f docker-compose.gcp.yml restart dashboard-api

# Pull latest images (built by CI/CD) and restart
docker compose -f docker-compose.gcp.yml pull
docker compose -f docker-compose.gcp.yml up -d --remove-orphans
```

## Recurring Analysis Scripts

All scripts require `DATABASE_URL` environment variable pointing to Timescale Cloud.

### Quick Status Check
```bash
NODE_TLS_REJECT_UNAUTHORIZED=0 DATABASE_URL="postgres://..." node scripts/check-status.js
```
Shows: total markets, active markets (24h), recent prices, trades today, paper account balance/equity/PnL, signals last hour.

### Trade Analysis
```bash
NODE_TLS_REJECT_UNAUTHORIZED=0 DATABASE_URL="postgres://..." node scripts/check-trades.js
```
Shows: last 10 trades with details, hourly trade breakdown (6h), 24h statistics, signal type distribution.

### System Activity
```bash
NODE_TLS_REJECT_UNAUTHORIZED=0 DATABASE_URL="postgres://..." node scripts/check-activity.js
```
Shows: market counts by category, price data freshness, recent price updates, optimization runs, current signal weights.

### Diagnose Losses
```bash
NODE_TLS_REJECT_UNAUTHORIZED=0 DATABASE_URL="postgres://..." node scripts/diagnose-loss.js
```
Analyzes recent trades to identify patterns in losing trades.

## Signal Generation Pipeline

1. **Data Collection**: data-collector fetches market prices every 5 seconds
2. **Signal Generation**: SignalEngine runs 11 generators (momentum, mean_reversion, OFI, MLOFI, Hawkes, volume_anomaly, spread_compression, cross_market_corr, price_divergence, attention_spike, news_sentiment)
3. **Signal Combination**: WeightedAverageCombiner combines signals with optimized weights, then applies `directionMultiplier`
4. **Execution**: AutoSignalExecutor opens/closes positions based on combined signals

### Current Configuration

- **Combiner thresholds**: minCombinedConfidence=0.43, minCombinedStrength=0.27
- **Direction multiplier**: +1.0 (no flip — see history below)
- **Market filter**: Excludes markets with Yes price <5% or >95%. NO 50/50 filter (removed intentionally).
- **Max positions**: 50 concurrent open positions
- **Signal interval**: 60 seconds

### Signal Directions (history of the flip)

The system has gone through two regimes:

1. **dm = -1 (flipped)** — original validated configuration. Empirical: 91.5% accuracy flipped vs 3.7% unflipped (188 trades, Apr 2026). Rationale: prediction-market signals were detecting information-driven moves as "overextension" and betting against them; flipping turned them into trend-followers.

2. **dm = +1 (no flip), since 2026-05-04** — empirical re-analysis on n=386 post-2026-04-07-reset trades showed dm=-1 produced 13.5% WR while the counter direction would have hit 84.7%. Signal-generator changes since the original validation made raw outputs already correctly directional, so the -1 had become a double-flip producing the inverse of the intended behaviour. New baseline: +1.

If a future regression takes WR back below ~30% for several days, the right diagnostic is the counter-WR-vs-actual-WR-by-side query (see the `daily-autoreview-analysis` skill): a counter-WR materially above the actual-WR is the signature of a directional inversion.

### Market Selection (intentional design)

`MarketScorer.tradeabilityScore()` gives maximum score (1.0) to balanced markets (30-70% price).
This is NOT a bug — it replaced the old 50/50 dead zone. Design doc: `docs/plans/2026-04-05-market-selection-dual-strategy-design.md`.
**Do NOT revert the tradeability curve. The tests match the current spec.**

## System Invariants (for debugging and review)

Rules that MUST hold. When data violates one, there's a bug.

### Position Lifecycle
- All position closes MUST go through `PositionClosingService` (`packages/dashboard/src/services/PositionClosingService.ts`)
- `paper_positions` with `closed_at IS NOT NULL` must have `size = 0` (otherwise: zombie — capital trapped)
- Every buy trade should have a corresponding sell trade eventually (buy count >> sell count = positions lost)
- SHORT positions are stored in the held-token frame: `token_id`, `avg_entry_price`,
  `current_price` and `paper_trades.executed_price` are the NO token's. `(exit − entry) × size`
  in `PositionClosingService` is correct for both sides. Before calling a SHORT loss "phantom
  PnL", check: token is NO (`token_id <> clob_token_id_yes`), BUY/SELL fills are NO prices, and
  `(sell − buy) × size − exit_fee ≈ realized_pnl` (verified on positions 12951/12954/12955,
  2026-05-28).

### Capital Accounting
- Fees: `realized_pnl` is net of the EXIT fee only; the entry fee is a pure capital outflow.
  `total_fees_paid` counts both legs. So with 0 open positions
  `current_capital == initial + total_realized_pnl − Σentry_fee`. The authoritative check is
  `capital_matches_cashflows` (reconstructs cash leg by leg from `paper_trades`); the old
  `unexplained_diff` double-subtracted the exit fee (PR #262, 2026-05-22).
- `paper_account.total_realized_pnl` must equal `SUM(realized_pnl)` from all closed positions
- **Known historical gap**: Pre-reset trade data exists in DB. Use `paper_account.last_reset_at` for post-reset trade analysis — do NOT hardcode dates.

### Historical Bug Patterns
- Services bypassing PositionClosingService with direct SQL
- ON CONFLICT upserts not resetting all fields (e.g., `closed_at`)
- Hardcoded config values that should read env vars
- Formula asymmetry (e.g., peak uses equity but drawdown uses capital-only)

## Analysis principles

- Any edge estimate used to decide (t-stat, Sharpe, WR, backtest, shadow PnL, a bet's EV) is
  computed net of spread + fees and reported next to the gross figure. Gross estimates got the
  sign right and the magnitude wrong four times (shadow with no fees; P2 t=+8 → 0/7 live,
  2026-05-12; backtest without the 4h exit, PR #204; FLB +3 % → ≈0 at real cost, PR #304).

## Key Environment Variables

- The LLM provider is chosen by configuration: NewsCollector via `LLM_PROVIDER`
  (`LLMProvider.ts`); the agent-trader via `ANTHROPIC_BASE_URL` → OpenRouter (PR #350).

```bash
# Database
DATABASE_URL=postgres://...
NODE_TLS_REJECT_UNAUTHORIZED=0  # Required for Timescale Cloud

# Trading
INITIAL_CAPITAL=10000
MAX_DRAWDOWN=0.15
MAX_DAILY_LOSS=500

# Risk Protection
ENABLE_RISK_PROTECTION=true
MAX_EXPOSURE_PER_MARKET=0.03
MAX_TOTAL_EXPOSURE=0.60

# Executor
EXECUTOR_MIN_CONFIDENCE=0  # Uses combiner thresholds instead
EXECUTOR_MIN_STRENGTH=0
EXECUTOR_MAX_OPEN_POSITIONS=50
```

### Before deleting or rotating a GitHub Actions secret

Prove it is unused first, and paste the output into the message that proposes the change:

```bash
MSYS_NO_PATHCONV=1 git grep -n <SECRET_NAME> origin/main -- .github scripts
```

Check `origin/main`, not the working tree, which can be weeks behind.

## Common Operations

### Check if system is generating signals
```bash
# View dashboard logs on GCP
gcloud compute ssh polymarket-vm --zone=us-east1-b -- \
  'docker compose -f docker-compose.gcp.yml logs --tail=100 dashboard-api | grep -E "(signals generated|executed|Signal)"'
```

### Verify price collection
```bash
NODE_TLS_REJECT_UNAUTHORIZED=0 DATABASE_URL="..." node -e "
const { Pool } = require('pg');
const pool = new Pool({ connectionString: process.env.DATABASE_URL });
pool.query('SELECT COUNT(*) as count, MAX(time) as latest FROM price_history WHERE time > NOW() - INTERVAL \\'1 hour\\'')
  .then(r => console.log('Prices last hour:', r.rows[0]))
  .then(() => pool.end());
"
```

### Force signal computation
```bash
curl -X POST http://34.68.123.XXX:3001/api/signals/compute
```

## Troubleshooting

### No signals being generated
1. Check market filtering - may have filtered all markets with extreme prices
2. Verify price data is being collected (check-status.js)
3. Check SignalEngine logs for "Filtered X markets"

### Signals generated but not executed
1. Check existing positions count vs maxOpenPositions
2. Verify signal confidence/strength meets thresholds
3. Check AutoSignalExecutor logs for rejection reasons

### VM out of memory
- e2-micro has only 1GB RAM
- TimescaleDB: 280MB limit
- Data-collector: 100MB limit
- Dashboard-api: 200MB limit
- If OOM, restart with `docker compose restart`
