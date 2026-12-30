# Loyalty points history

Proposed by the checkout team. Today each customer row has one `points` number.
Customers ask why it changed and we can't say, so we will keep every change.

A new `point_changes` table gets a row for each change. Checkout, refunds and the
birthday job each write their own rows. Each one also adds up the customer's rows
and sets the member level, using the same rule: silver from 500, gold from 2,000.

We test it on staging: start all three services and the database, place an order,
refund it, wait for the birthday job at midnight, then look at the level.

On release night a script turns each `points` number into one starting row and
drops the `points` column. Then we deploy the three services together.
