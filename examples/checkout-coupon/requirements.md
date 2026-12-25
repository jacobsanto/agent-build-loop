---
feature: checkout-coupon
status: in-review
risk: high
risk_reason: a wrong discount charges a customer the wrong amount
---
# Coupon code at checkout
*Fictional example.*

## Goal
A customer enters a coupon and sees the new total before paying.

## Requirements
- R1 A valid percentage coupon lowers the total, rounded to the cent.
- R2 An expired or unknown coupon changes nothing and says why.
- R3 A coupon can be used once per order, even with a double click.

## Out of scope
Stacking coupons, free shipping.

## Decisions I made on my own
- The discount applies before tax. Please confirm.
