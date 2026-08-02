# Pine strategy usage

## Chart setup

1. Open the desired NQ or MNQ continuous-contract chart in TradingView.
2. Select a standard five-minute candlestick chart, not Heikin Ashi, Renko, or another synthetic chart type.
3. Enable the electronic/extended futures session. The strategy expects the full CME session and Chicago time.
4. Open Pine Editor, paste the contents of `wickless_red4h_ema_strategy.pine`, save it, and choose **Add to chart**.
5. Confirm that TradingView's four-hour bars begin at 17:00, 21:00, 01:00, 05:00, 09:00, and 13:00 Chicago time. A different session template can change four-hour alignment and therefore change signals.

## Default rules

The strategy enables both directions by default. Use **Enabled trade directions** to select `Both`, `Long only`, or `Short only`.

### Long

- Five-minute green candle: `close > open`.
- Lower wick: `(open - low) / syminfo.mintick <= 4`.
- Current live four-hour candle: red (`close < current 4H open`).
- Live four-hour EMA50 z-score: `>= -2` and `< 0`.
- Entry: signal-bar close.

### Short

- Five-minute red candle: `close < open`.
- Upper wick: `(high - open) / syminfo.mintick <= 4`.
- Current live one-hour candle: green.
- Current live two-hour candle: red.
- Current live four-hour candle: red.
- Entry: signal-bar close.
- No EMA filter is applied to shorts; a mirrored short EMA rule was not part of the completed research.

This short combination was the strongest repeated higher-timeframe-color conjunction in the available exact two-bar research. It produced 806 development signals with +1.53 average ticks, +1.50 median ticks, +1.29 trimmed-average ticks, and 1.092 profit factor in 2024-2025. In 2026 it produced 151 signals with +5.36 average ticks, +7 median ticks, +2.59 trimmed-average ticks, and 1.181 profit factor. It was selected after comparing combinations across both periods, so those figures are selection evidence rather than untouched validation.

### Shared position management

- Long initial stop: the wickless signal candle's low.
- Short initial stop: the wickless signal candle's high.
- Trail activation: one signal-candle body in profit from the entry price.
- Trailing distance after activation: one signal-candle body behind the best price reached. At the activation threshold, this begins at approximately the entry price (breakeven).
- To keep all three modes on the same comparable signal universe, entries after 15:35 Chicago are skipped because an exact two-bar exit would fall after 15:45.
- Any position still open at 15:45 Chicago is force-closed.
- Commission and slippage default to zero, matching the Python research tests.

The **Exit mode** input provides three comparisons:

- `Body trail only` (default): use the wickless-low/high stop and body-sized trailing stop with no fixed holding-period exit.
- `Body trail + exact 2-bar exit`: use the protective/trailing exit, but close any survivor at the exact second subsequent five-minute bar close.
- `Exact 2-bar only`: reproduce the prior strategy version without the stop or trail.

## Visuals

- Green triangle labeled `L`: qualifying strategy entry.
- Red triangle labeled `S`: qualifying short entry.
- Green or red entry label: initial stop, trailing activation price, and body-sized trailing distance. TradingView's strategy fill markers show the actual exit.
- Small orange circle: wickless long in a live red four-hour candle rejected by the z-score filter.
- Light red background: current four-hour candle is red.
- Yellow line: causal live four-hour EMA50.
- Blue lines: live EMA50 plus/minus one standard deviation.
- Purple lines: live EMA50 plus/minus two standard deviations.
- Top-right table: live z-score, EMA direction, and defined trend state for 5m, 15m, 1h, 2h, and 4h.

## Important differences from the Python research series

The Python research uses a volume-selected, non-back-adjusted continuous NQ approximation. TradingView's NQ1!/MNQ1! construction and historical depth may differ around contract rolls, so signal counts and results need not match exactly. The Pine strategy intentionally uses the chart symbol and session template so the displayed trades match the visible chart.

TradingView strategies maintain one net position and cannot hold independent long and short positions simultaneously. With `Both` enabled, a qualifying signal opposite the open position reverses the strategy position. Use `Long only` and `Short only` for isolated side-by-side tests.

`process_orders_on_close` places the entry at the signal-bar close. Immediate close orders reproduce the research assumption only when an exact two-bar exit mode is selected. These are backtest assumptions; a live alert generated at a completed bar cannot guarantee the displayed closing price.

The strategy enables TradingView's bar magnifier to improve historical stop and trail fills when lower-timeframe data is available. Built-in trailing stops update intrabar in realtime, while historical results depend on the broker emulator's available intrabar data and price-path assumptions. Therefore, validate important fills on a lower timeframe and expect historical results to change when bar-magnifier coverage differs.
