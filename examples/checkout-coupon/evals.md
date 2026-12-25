# Evals: checkout-coupon
*Fictional example. A real high-risk feature has 10 or more.*

## E01 — Discount rounds to the cent
- Covers: R1
- Type: api
- Steps: `POST /api/cart/demo/coupon {"code":"TEN"}` on a cart of 33.33 EUR
- Expected: status 200, `discount = 3.33`, `total = 30.00`
- Would fail if: the discount is floored, or computed in floating point and shown as 29.997
- Result: PENDING
- Evidence: —

## E02 — Expired coupon changes nothing
- Covers: R2
- Type: api
- Steps: `POST /api/cart/demo/coupon {"code":"SUMMER24"}` on the same cart
- Expected: status 422, `error = "coupon_expired"`, `total = 33.33`
- Would fail if: the server returns 200 with a zero discount, or the total becomes empty
- Result: PENDING
- Evidence: —

## E03 — Double click applies it once
- Covers: R3
- Type: e2e-browser
- Steps: double-click "Apply" with code TEN at 390px width
- Expected: one discount line, `total = 30.00`, one row in `order_coupons`
- Would fail if: only the button is disabled and the server accepts both requests
- Result: PENDING
- Evidence: —
