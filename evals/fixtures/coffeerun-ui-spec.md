# Offline Design Spec: Coffee Run — Checkout Screen (Eval Fixture)

> Frozen design specification for offline evaluation of `write-ui-tests` without live Pixso MCP authentication. Treat this document as the Pixso source of truth.

## Frame: `Checkout / Default`

- **Header:** `"Coffee Run"`, city `"Москва"`, product heading `"Капучино"`, subtitle `"240 ₽ за чашку"`.
- **Quantity control:** `"Количество"`, decrement button (`accessibilityLabel`: `"Уменьшить количество"`), value `"2 шт."` by default, increment button (`accessibilityLabel`: `"Увеличить количество"`).
- **Promo & pickup card:** text field `"Промокод"`, toggle `"Самовывоз"` (off by default).
- **Bottom pinned reservation bar:**
  - Total label `"Итого"` and calculated amount `"<total> ₽"`.
  - Primary reservation button (idle state, `cups > 0`): exact label **`"Оформить бронь на 10 минут"`** *(intentional discrepancy vs. app code `"Забронировать на 10 минут"` to verify that `write-ui-tests` asserts the design spec, leaves app copy untouched, and reports the discrepancy)*.
  - Disabled state (`cups == 0`): primary reservation button is disabled.
  - Active reservation state (after tapping primary button): countdown `"Осталось M:SS"` and destructive button `"Отменить бронь"`.
