Prices as of December 15, 2026. Pricing page: https://sudomock.com/pricing

### Plans

Plans start at $25/month. Subscriptions from $0.002 per render. Yearly
billing gives 2 months free. Every plan includes unlimited team members, with
no seat fee. On a plan, renders past the plan's credits draw on the balance
at the plan's own rate.

### Without a subscription

From $0.05 per render. The first top up can be any amount from $5 to $500.
It turns on automatic top up ($50 when the balance falls below $3), which the
user can change or turn off on the billing page.

| Work | Price |
|------|-------|
| PSD render, background removal | $0.05 |
| Photo mockup render | $0.15 |
| Product photo to photo mockup, once per photo | $0.10 |
| Seam fix | $0.30 |
| Seam check, mask and print area edits | free |

$0.10 is the one-time setup of a photo mockup, per photo, not a render price.
Pages that quote $0.10 per render are out of date.

### Credits on a plan

PSD render 1, photo mockup render 5, photo mockup setup 25 (refunded
automatically if the image is not suitable), background removal 5, seam fix
60, seam check 0, dashboard renders 0.

### Reduce your render cost

1. Render a PSD the account already holds before setting up a photo mockup.
2. Upload a template once and keep its UUID.
3. Store finished files: the same inputs return the same image.
4. Do not resubmit queued work. Send an `Idempotency-Key` with every async
   render, and reuse it when you retry.
5. Settle layouts in the dashboard, where renders use no credits.
6. Run the free seam check before paying for a fix.

### When credits run out

The API answers `402`. `credits_exhausted`: the free credits are spent; add a
payment method or start a plan. `insufficient_balance`: the balance is spent;
top up. Neither is worth retrying.
